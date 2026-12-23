from pathlib import Path
from typing import Literal

from cryptography.fernet import Fernet
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from bidclarity.core.windows_key_acl import (
    validate_windows_key_acl,
    validate_windows_private_data_file,
    validate_windows_private_directory,
)

ROOT = Path(__file__).resolve().parents[5]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BC_", extra="ignore")
    mode: Literal["local_fixture", "local_private"] = "local_fixture"
    database_url: str = ""
    session_ttl_seconds: int = Field(default=7200, ge=60, le=86400)
    research_mode: Literal["fixture"] = "fixture"
    learn_cache_ttl_seconds: int = Field(default=86400, ge=0, le=604800)
    private_encryption_key: str = Field(default="", repr=False)
    private_encryption_key_file: str = ""
    private_processing_approved: bool = False
    private_hostname: str = "localhost"

    @model_validator(mode="after")
    def private_gate(self) -> "Settings":
        if self.mode == "local_private":
            if not self.private_processing_approved:
                raise ValueError("Private processing policy approval is required")
            if not self.private_encryption_key_file or self.private_encryption_key:
                raise ValueError(
                    "Local private mode requires a key file, not a direct environment key"
                )
            key_path = Path(self.private_encryption_key_file)
            if not key_path.is_absolute():
                key_path = ROOT / key_path
            validate_windows_key_acl(key_path)
            self.private_encryption_key = key_path.read_text(encoding="utf-8").strip()
            try:
                Fernet(self.private_encryption_key.encode())
            except (ValueError, TypeError) as exc:
                raise ValueError("A valid private encryption key is required") from exc
            if self.database_url:
                raise ValueError("Local private mode requires its isolated local database")
            if (
                not self.private_hostname
                or "/" in self.private_hostname
                or ":" in self.private_hostname
            ):
                raise ValueError("Private hostname must be a hostname without scheme or port")
        return self

    def db_url(self) -> str:
        if self.mode == "local_private":
            path = ROOT / ".local" / "bidclarity-private.db"
            path.parent.mkdir(parents=True, exist_ok=True)
            validate_windows_private_directory(path.parent)
            for existing in (path, Path(f"{path}-wal"), Path(f"{path}-shm")):
                if existing.exists() or existing.is_symlink():
                    validate_windows_private_data_file(existing)
            return f"sqlite:///{path.as_posix()}"
        if self.database_url:
            return self.database_url
        path = ROOT / ".local" / "bidclarity-fixture.db"
        path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{path.as_posix()}"
