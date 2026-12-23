"""Local operator commands. Passwords are prompted, never command-line arguments."""

import argparse
from getpass import getpass

from cryptography.fernet import Fernet
from sqlalchemy import delete, select

from bidclarity.application.private_vault import PrivateVault, password_hash
from bidclarity.core.errors import DomainError
from bidclarity.core.settings import ROOT, Settings
from bidclarity.core.windows_key_acl import restrict_new_key
from bidclarity.persistence.database import (
    Database,
    private_memberships,
    private_projects,
    private_sessions,
    private_users,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Local private account administration")
    parser.add_argument(
        "action", choices=["generate-key", "add-user", "reset-password", "remove-user"]
    )
    parser.add_argument("username", nargs="?")
    args = parser.parse_args()
    if args.action == "generate-key":
        path = ROOT / ".local" / "private.key"
        path.parent.mkdir(parents=True, exist_ok=True)
        created = False
        try:
            with path.open("x", encoding="utf-8") as file:
                created = True
                restrict_new_key(path)
                file.write(Fernet.generate_key().decode())
        except BaseException:
            if created:
                path.unlink(missing_ok=True)
            raise
        print(f"Private key created at {path}. Keep it separate from backups and source control.")
        return
    if not args.username:
        parser.error("Username required")
    settings = Settings()
    vault = PrivateVault(Database(settings.db_url()), settings)
    if args.action == "add-user":
        password = getpass("New password (at least 14 characters): ")
        if password != getpass("Repeat password: "):
            raise SystemExit("Passwords did not match")
        vault.add_user(args.username, password)
    elif args.action == "reset-password":
        import secrets

        password = getpass("New password (at least 14 characters): ")
        if len(password) < 14 or password != getpass("Repeat password: "):
            raise SystemExit("Password invalid or confirmation did not match")
        salt = secrets.token_bytes(16)
        with vault.db.transaction() as conn:
            user = conn.scalar(
                select(private_users.c.id).where(private_users.c.username == args.username)
            )
            if not user:
                raise DomainError("User not found", 404)
            conn.execute(
                private_users.update()
                .where(private_users.c.id == user)
                .values(salt=salt.hex(), password_hash=password_hash(password, salt))
            )
            conn.execute(delete(private_sessions).where(private_sessions.c.user_id == user))
    elif args.action == "remove-user":
        with vault.db.transaction() as conn:
            user = conn.scalar(
                select(private_users.c.id).where(private_users.c.username == args.username)
            )
            if not user:
                raise DomainError("User not found", 404)
            if conn.scalar(
                select(private_projects.c.id).where(private_projects.c.owner_id == user)
            ):
                raise DomainError("Transfer or delete owned projects before removing user", 409)
            conn.execute(delete(private_sessions).where(private_sessions.c.user_id == user))
            conn.execute(delete(private_memberships).where(private_memberships.c.user_id == user))
            conn.execute(delete(private_users).where(private_users.c.id == user))
    print(f"{args.action} completed for {args.username}")


if __name__ == "__main__":
    main()
