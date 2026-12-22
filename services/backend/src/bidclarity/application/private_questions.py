"""Human-authored, source-linked clarifications; no model or provider calls."""

import hashlib
import json
import time
from collections.abc import Mapping
from io import BytesIO
from pathlib import PurePosixPath
from uuid import uuid4

from openpyxl import Workbook
from sqlalchemy import func, insert, select, update
from sqlalchemy.engine import Connection

from bidclarity.application.private_vault import PrivateVault
from bidclarity.core.errors import DomainError
from bidclarity.persistence.database import private_issues, private_questions


def safe_cell(value: str) -> str:
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


class PrivateQuestions:
    def __init__(self, vault: PrivateVault):
        self.vault = vault

    def _item(self, row: Mapping) -> dict:
        cipher = self.vault.cipher
        return {
            "id": row["id"],
            "document_id": row["document_id"],
            "document_sha256": row["document_sha256"],
            "excerpt": cipher.decrypt(row["encrypted_excerpt"]).decode(),
            "question": cipher.decrypt(row["encrypted_question"]).decode(),
            "impact": cipher.decrypt(row["encrypted_impact"]).decode(),
            "revision": row["revision"],
            "state": row["state"],
        }

    def list_questions(self, actor: str, project_id: str) -> list[dict]:
        with self.vault.db.transaction() as conn:
            self.vault._role(conn, actor, project_id)
            rows = (
                conn.execute(
                    select(private_questions)
                    .where(private_questions.c.project_id == project_id)
                    .order_by(private_questions.c.created_at)
                )
                .mappings()
                .all()
            )
            return [self._item(row) for row in rows]

    def create(
        self,
        actor: str,
        project_id: str,
        document_id: str,
        excerpt: str,
        question: str,
        impact: str,
    ) -> dict:
        if not (
            12 <= len(excerpt) <= 800 and 15 <= len(question) <= 2000 and 5 <= len(impact) <= 500
        ):
            raise DomainError(
                "Provide a source excerpt, a specific question and its bid impact", 422
            )
        with self.vault.db.transaction() as conn:
            source = self.vault._document(conn, actor, project_id, document_id)
            text = self.vault.cipher.decrypt(source["encrypted_text"]).decode()
            if excerpt not in text:
                raise DomainError("Source excerpt must match extracted document text exactly", 422)
            item_id = str(uuid4())
            conn.execute(
                insert(private_questions).values(
                    id=item_id,
                    project_id=project_id,
                    document_id=document_id,
                    document_sha256=source["sha256"],
                    encrypted_excerpt=self.vault.cipher.encrypt(excerpt.encode()),
                    encrypted_question=self.vault.cipher.encrypt(question.strip().encode()),
                    encrypted_impact=self.vault.cipher.encrypt(impact.strip().encode()),
                    revision=1,
                    state="draft",
                    created_by=actor,
                    created_at=time.time(),
                )
            )
            self.vault._event(conn, actor, "draft-question", item_id)
            return {
                "id": item_id,
                "document_id": document_id,
                "document_sha256": source["sha256"],
                "excerpt": excerpt,
                "question": question.strip(),
                "impact": impact.strip(),
                "revision": 1,
                "state": "draft",
            }

    def revise(
        self,
        actor: str,
        project_id: str,
        question_id: str,
        expected_revision: int,
        question: str,
        impact: str,
    ) -> dict:
        if not (15 <= len(question) <= 2000 and 5 <= len(impact) <= 500):
            raise DomainError("Question and impact are required", 422)
        with self.vault.db.transaction() as conn:
            self.vault._role(conn, actor, project_id)
            row = (
                conn.execute(
                    select(private_questions).where(
                        private_questions.c.id == question_id,
                        private_questions.c.project_id == project_id,
                    )
                )
                .mappings()
                .first()
            )
            if not row:
                raise DomainError("Question not found", 404)
            if row["revision"] != expected_revision:
                raise DomainError("Question changed; reload before editing", 409)
            conn.execute(
                update(private_questions)
                .where(private_questions.c.id == question_id)
                .values(
                    encrypted_question=self.vault.cipher.encrypt(question.strip().encode()),
                    encrypted_impact=self.vault.cipher.encrypt(impact.strip().encode()),
                    revision=expected_revision + 1,
                    state="draft",
                    approved_by=None,
                )
            )
            self.vault._event(conn, actor, "revise-question", question_id)
            return {
                **self._item(dict(row)),
                "question": question.strip(),
                "impact": impact.strip(),
                "revision": expected_revision + 1,
                "state": "draft",
            }

    def approve(
        self, actor: str, project_id: str, question_id: str, expected_revision: int
    ) -> dict:
        with self.vault.db.transaction() as conn:
            if self.vault._role(conn, actor, project_id) != "owner":
                raise DomainError("Only the project owner can approve client questions", 403)
            row = (
                conn.execute(
                    select(private_questions).where(
                        private_questions.c.id == question_id,
                        private_questions.c.project_id == project_id,
                    )
                )
                .mappings()
                .first()
            )
            if not row:
                raise DomainError("Question not found", 404)
            if row["revision"] != expected_revision or row["state"] != "draft":
                raise DomainError("Question changed or is not a current draft", 409)
            source = self.vault._document(conn, actor, project_id, row["document_id"])
            if source["sha256"] != row["document_sha256"]:
                raise DomainError("Source document changed", 409)
            conn.execute(
                update(private_questions)
                .where(private_questions.c.id == question_id)
                .values(state="approved", approved_by=actor)
            )
            self.vault._event(conn, actor, "approve-question", question_id)
            return {**self._item(dict(row)), "state": "approved"}

    def _preview_payload(self, conn: Connection, actor: str, project_id: str) -> dict:
        rows = (
            conn.execute(
                select(private_questions)
                .where(
                    private_questions.c.project_id == project_id,
                    private_questions.c.state == "approved",
                )
                .order_by(private_questions.c.created_at)
            )
            .mappings()
            .all()
        )
        if not rows:
            raise DomainError("Approve at least one current question before issuing", 409)
        visible = []
        versions = []
        for index, row in enumerate(rows, 1):
            source = self.vault._document(conn, actor, project_id, row["document_id"])
            if source["sha256"] != row["document_sha256"]:
                raise DomainError("Source document changed; review questions", 409)
            name = self.vault.cipher.decrypt(source["encrypted_name"]).decode()
            visible.append(
                {
                    "reference": f"Q-{index:03d}",
                    "question": self.vault.cipher.decrypt(row["encrypted_question"]).decode(),
                    "source_document": PurePosixPath(name).name,
                }
            )
            versions.append([row["id"], row["revision"], row["document_sha256"]])
        digest = hashlib.sha256(
            json.dumps(
                {"rows": visible, "versions": versions}, sort_keys=True, ensure_ascii=False
            ).encode()
        ).hexdigest()
        return {"digest": digest, "rows": visible}

    def preview(self, actor: str, project_id: str) -> dict:
        with self.vault.db.transaction() as conn:
            if self.vault._role(conn, actor, project_id) != "owner":
                raise DomainError("Only the project owner can preview client questions", 403)
            return self._preview_payload(conn, actor, project_id)

    def issue(self, actor: str, project_id: str, preview_digest: str) -> dict:
        with self.vault.db.transaction() as conn:
            if self.vault._role(conn, actor, project_id) != "owner":
                raise DomainError("Only the project owner can issue client questions", 403)
            payload = self._preview_payload(conn, actor, project_id)
            if payload["digest"] != preview_digest:
                raise DomainError("Client preview changed; preview again before issuing", 409)
            rows = payload["rows"]
            book = Workbook()
            sheet = book.active
            assert sheet is not None
            sheet.title = "Client clarifications"
            sheet.append(
                ["Reference", "Question", "Source document", "Client response", "Response date"]
            )
            for row in rows:
                sheet.append(
                    [
                        row["reference"],
                        safe_cell(row["question"]),
                        safe_cell(row["source_document"]),
                        "",
                        "",
                    ]
                )
            sheet.freeze_panes = "A2"
            output = BytesIO()
            book.save(output)
            contents = output.getvalue()
            number = (
                conn.scalar(
                    select(func.max(private_issues.c.number)).where(
                        private_issues.c.project_id == project_id
                    )
                )
                or 0
            ) + 1
            issue_id = str(uuid4())
            sha256 = hashlib.sha256(contents).hexdigest()
            conn.execute(
                insert(private_issues).values(
                    id=issue_id,
                    project_id=project_id,
                    number=number,
                    question_count=len(rows),
                    encrypted_workbook=self.vault.cipher.encrypt(contents),
                    sha256=sha256,
                    issued_by=actor,
                    created_at=time.time(),
                )
            )
            self.vault._event(conn, actor, "issue-questions", issue_id)
            return {"id": issue_id, "number": number, "sha256": sha256, "question_count": len(rows)}

    def issues(self, actor: str, project_id: str) -> list[dict]:
        with self.vault.db.transaction() as conn:
            self.vault._role(conn, actor, project_id)
            rows = (
                conn.execute(
                    select(private_issues)
                    .where(private_issues.c.project_id == project_id)
                    .order_by(private_issues.c.number)
                )
                .mappings()
                .all()
            )
            return [
                {
                    "id": row["id"],
                    "number": row["number"],
                    "sha256": row["sha256"],
                    "question_count": row["question_count"],
                }
                for row in rows
            ]

    def workbook(self, actor: str, project_id: str, issue_id: str) -> bytes:
        with self.vault.db.transaction() as conn:
            self.vault._role(conn, actor, project_id)
            row = conn.execute(
                select(private_issues.c.encrypted_workbook).where(
                    private_issues.c.project_id == project_id, private_issues.c.id == issue_id
                )
            ).first()
            if not row:
                raise DomainError("Issued register not found", 404)
            return self.vault.cipher.decrypt(row.encrypted_workbook)
