"""Local, no-model private intake with user and opportunity membership checks."""

import hashlib
import hmac
import re
import secrets
import time
from uuid import uuid4

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.engine import Connection

from bidclarity.core.errors import DomainError
from bidclarity.core.settings import Settings
from bidclarity.parsers.private_pack import extract_private_isolated
from bidclarity.persistence.database import (
    Database,
    private_documents,
    private_events,
    private_issues,
    private_login_attempts,
    private_memberships,
    private_projects,
    private_questions,
    private_sessions,
    private_users,
)

USERNAME = re.compile(r"^[a-z][a-z0-9._-]{2,39}$")
FILENAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,175}\.(pdf|docx|xlsx)$", re.I)
PATH_SEGMENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}$")


def safe_document_name(name: str) -> bool:
    parts = name.split("/")
    return (
        len(name) <= 240
        and 1 <= len(parts) <= 8
        and all(part not in {".", ".."} and PATH_SEGMENT.fullmatch(part) for part in parts[:-1])
        and bool(FILENAME.fullmatch(parts[-1]))
    )


def password_hash(password: str, salt: bytes) -> str:
    return hashlib.scrypt(
        password.encode(), salt=salt, n=16384, r=8, p=1, maxmem=64 * 1024 * 1024
    ).hex()


class PrivateVault:
    def __init__(self, db: Database, settings: Settings):
        if settings.mode != "local_private":
            raise ValueError("Private vault requires local_private mode")
        self.db = db
        self.cipher = Fernet(settings.private_encryption_key.encode())
        self.session_ttl = settings.session_ttl_seconds

    def _event(self, conn: Connection, actor: str, action: str, target: str) -> None:
        conn.execute(
            insert(private_events).values(
                id=str(uuid4()),
                actor_id=actor,
                action=action,
                target_id=target,
                created_at=time.time(),
            )
        )

    def add_user(self, username: str, password: str) -> None:
        if not USERNAME.fullmatch(username) or len(password) < 14:
            raise DomainError("Username or password does not meet local policy", 422)
        salt = secrets.token_bytes(16)
        with self.db.transaction() as conn:
            if conn.scalar(select(private_users.c.id).where(private_users.c.username == username)):
                raise DomainError("User already exists", 409)
            conn.execute(
                insert(private_users).values(
                    id=str(uuid4()),
                    username=username,
                    salt=salt.hex(),
                    password_hash=password_hash(password, salt),
                )
            )

    def login(self, username: str, password: str) -> tuple[str, float]:
        failure = False
        with self.db.transaction() as conn:
            conn.execute(
                delete(private_login_attempts).where(
                    private_login_attempts.c.created_at < time.time() - 900
                )
            )
            attempts = (
                conn.scalar(
                    select(func.count())
                    .select_from(private_login_attempts)
                    .where(private_login_attempts.c.username == username)
                )
                or 0
            )
            if attempts >= 5:
                raise DomainError("Login temporarily unavailable; retry in 15 minutes", 429)
            row = (
                conn.execute(select(private_users).where(private_users.c.username == username))
                .mappings()
                .first()
            )
            # The same KDF runs for an unknown username to reduce account enumeration.
            salt = bytes.fromhex(row["salt"]) if row else b"\x00" * 16
            candidate = password_hash(password, salt)
            if not row or not hmac.compare_digest(candidate, row["password_hash"]):
                conn.execute(
                    insert(private_login_attempts).values(
                        id=str(uuid4()), username=username[:80], created_at=time.time()
                    )
                )
                failure = True
            else:
                conn.execute(
                    delete(private_login_attempts).where(
                        private_login_attempts.c.username == username
                    )
                )
                token = secrets.token_urlsafe(32)
                expires_at = time.time() + self.session_ttl
                conn.execute(
                    delete(private_sessions).where(private_sessions.c.expires_at <= time.time())
                )
                conn.execute(
                    insert(private_sessions).values(
                        token_hash=hashlib.sha256(token.encode()).hexdigest(),
                        user_id=row["id"],
                        expires_at=expires_at,
                    )
                )
                self._event(conn, row["id"], "login", row["id"])
        if failure:
            raise DomainError("Invalid credentials", 401)
        return token, expires_at

    def authenticate(self, token: str) -> str:
        with self.db.transaction() as conn:
            user_id = conn.scalar(
                select(private_sessions.c.user_id).where(
                    private_sessions.c.token_hash == hashlib.sha256(token.encode()).hexdigest(),
                    private_sessions.c.expires_at > time.time(),
                )
            )
            if not user_id:
                raise DomainError("Private session expired or invalid", 401)
            return str(user_id)

    def logout(self, token: str) -> None:
        with self.db.transaction() as conn:
            conn.execute(
                delete(private_sessions).where(
                    private_sessions.c.token_hash == hashlib.sha256(token.encode()).hexdigest()
                )
            )

    def _role(self, conn: Connection, user_id: str, project_id: str) -> str:
        role = conn.scalar(
            select(private_memberships.c.role).where(
                private_memberships.c.project_id == project_id,
                private_memberships.c.user_id == user_id,
            )
        )
        if not role:
            raise DomainError("Private project not found", 404)
        return str(role)

    def create_project(self, user_id: str, name: str) -> dict:
        if not name.strip() or len(name) > 120:
            raise DomainError("Use a project alias under 120 characters", 422)
        project_id = str(uuid4())
        with self.db.transaction() as conn:
            conn.execute(
                insert(private_projects).values(
                    id=project_id,
                    encrypted_name=self.cipher.encrypt(name.strip().encode()),
                    owner_id=user_id,
                    created_at=time.time(),
                )
            )
            conn.execute(
                insert(private_memberships).values(
                    project_id=project_id, user_id=user_id, role="owner"
                )
            )
            self._event(conn, user_id, "create-project", project_id)
        return {"id": project_id, "name": name.strip(), "role": "owner"}

    def list_projects(self, user_id: str) -> list[dict]:
        with self.db.transaction() as conn:
            rows = (
                conn.execute(
                    select(private_projects, private_memberships.c.role)
                    .join(
                        private_memberships,
                        private_projects.c.id == private_memberships.c.project_id,
                    )
                    .where(private_memberships.c.user_id == user_id)
                )
                .mappings()
                .all()
            )
            return [
                {
                    "id": row["id"],
                    "name": self.cipher.decrypt(row["encrypted_name"]).decode(),
                    "role": row["role"],
                }
                for row in rows
            ]

    def add_member(self, actor: str, project_id: str, username: str) -> None:
        with self.db.transaction() as conn:
            if self._role(conn, actor, project_id) != "owner":
                raise DomainError("Only the project owner can add members", 403)
            member = conn.scalar(
                select(private_users.c.id).where(private_users.c.username == username)
            )
            if not member:
                raise DomainError("User not found", 404)
            if conn.scalar(
                select(private_memberships.c.role).where(
                    private_memberships.c.project_id == project_id,
                    private_memberships.c.user_id == member,
                )
            ):
                return
            conn.execute(
                insert(private_memberships).values(
                    project_id=project_id, user_id=member, role="member"
                )
            )
            self._event(conn, actor, "add-member", project_id)

    def upload(self, actor: str, project_id: str, name: str, data: bytes) -> dict:
        if not safe_document_name(name):
            raise DomainError("Use a safe relative PDF, DOCX or XLSX path", 422)
        with self.db.transaction() as conn:
            self._role(conn, actor, project_id)
        text, extraction_status, unprocessed = extract_private_isolated(name, data)
        document_id = str(uuid4())
        digest = hashlib.sha256(data).hexdigest()
        with self.db.transaction() as conn:
            self._role(conn, actor, project_id)
            conn.execute(
                insert(private_documents).values(
                    id=document_id,
                    project_id=project_id,
                    encrypted_name=self.cipher.encrypt(name.encode()),
                    sha256=digest,
                    encrypted_original=self.cipher.encrypt(data),
                    encrypted_text=self.cipher.encrypt(text.encode()),
                    extraction_status=extraction_status,
                    unprocessed=unprocessed,
                    created_at=time.time(),
                )
            )
            conn.execute(
                update(private_questions)
                .where(
                    private_questions.c.project_id == project_id,
                    private_questions.c.state == "approved",
                )
                .values(state="stale", approved_by=None)
            )
            self._event(conn, actor, "upload-document", document_id)
        return {
            "id": document_id,
            "name": name,
            "sha256": digest,
            "extraction_status": extraction_status,
            "unprocessed": unprocessed,
        }

    def _document(self, conn: Connection, actor: str, project_id: str, document_id: str) -> dict:
        self._role(conn, actor, project_id)
        row = (
            conn.execute(
                select(private_documents).where(
                    private_documents.c.id == document_id,
                    private_documents.c.project_id == project_id,
                )
            )
            .mappings()
            .first()
        )
        if not row:
            raise DomainError("Private document not found", 404)
        return dict(row)

    def list_documents(self, actor: str, project_id: str) -> list[dict]:
        with self.db.transaction() as conn:
            self._role(conn, actor, project_id)
            rows = (
                conn.execute(
                    select(private_documents).where(private_documents.c.project_id == project_id)
                )
                .mappings()
                .all()
            )
            return [
                {
                    "id": row["id"],
                    "name": self.cipher.decrypt(row["encrypted_name"]).decode(),
                    "sha256": row["sha256"],
                    "extraction_status": row["extraction_status"],
                    "unprocessed": row["unprocessed"],
                }
                for row in rows
            ]

    def get_document(
        self, actor: str, project_id: str, document_id: str, original: bool = False
    ) -> bytes | dict:
        with self.db.transaction() as conn:
            row = self._document(conn, actor, project_id, document_id)
            self._event(
                conn, actor, "download-original" if original else "read-document", document_id
            )
            try:
                if original:
                    return self.cipher.decrypt(row["encrypted_original"])
                return {
                    "id": row["id"],
                    "name": self.cipher.decrypt(row["encrypted_name"]).decode(),
                    "sha256": row["sha256"],
                    "extraction_status": row["extraction_status"],
                    "unprocessed": row["unprocessed"],
                    "text": self.cipher.decrypt(row["encrypted_text"]).decode(),
                }
            except InvalidToken as exc:
                raise DomainError("Private encryption key does not match stored data", 500) from exc

    def delete_document(self, actor: str, project_id: str, document_id: str) -> None:
        with self.db.transaction() as conn:
            self._document(conn, actor, project_id, document_id)
            if self._role(conn, actor, project_id) != "owner":
                raise DomainError("Only the project owner can delete documents", 403)
            conn.execute(
                delete(private_documents).where(
                    private_documents.c.id == document_id,
                    private_documents.c.project_id == project_id,
                )
            )
            conn.execute(
                delete(private_questions).where(
                    private_questions.c.project_id == project_id,
                    private_questions.c.document_id == document_id,
                )
            )
            # A prior workbook can contain text derived from this document.
            # Erasure of a source removes all stored project issue copies.
            conn.execute(delete(private_issues).where(private_issues.c.project_id == project_id))
            conn.execute(
                update(private_questions)
                .where(
                    private_questions.c.project_id == project_id,
                    private_questions.c.state == "approved",
                )
                .values(state="stale", approved_by=None)
            )
            self._event(conn, actor, "delete-document", document_id)

    def delete_project(self, actor: str, project_id: str) -> None:
        with self.db.transaction() as conn:
            if self._role(conn, actor, project_id) != "owner":
                raise DomainError("Only the project owner can delete a project", 403)
            conn.execute(
                delete(private_documents).where(private_documents.c.project_id == project_id)
            )
            conn.execute(
                delete(private_questions).where(private_questions.c.project_id == project_id)
            )
            conn.execute(delete(private_issues).where(private_issues.c.project_id == project_id))
            conn.execute(
                delete(private_memberships).where(private_memberships.c.project_id == project_id)
            )
            conn.execute(delete(private_projects).where(private_projects.c.id == project_id))
            self._event(conn, actor, "delete-project", project_id)
