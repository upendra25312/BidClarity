from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[5]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BC_", extra="ignore")
    mode: Literal["local_fixture"] = "local_fixture"
    database_url: str = ""
    session_ttl_seconds: int = Field(default=7200, ge=60, le=86400)
    research_mode: Literal["fixture"] = "fixture"
    learn_cache_ttl_seconds: int = Field(default=86400, ge=0, le=604800)

    def db_url(self) -> str:
        if self.database_url:
            return self.database_url
        path = ROOT / ".local" / "bidclarity-fixture.db"
        path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{path.as_posix()}"
