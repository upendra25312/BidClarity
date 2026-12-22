import hashlib
import json
import time
from collections.abc import Generator
from contextlib import contextmanager
from typing import Any

from sqlalchemy import (
    JSON,
    Column,
    Float,
    Integer,
    LargeBinary,
    MetaData,
    String,
    Table,
    create_engine,
    event,
    select,
    update,
)
from sqlalchemy.engine import Connection, Engine

from bidclarity.core.errors import DomainError
from bidclarity.schemas.models import Opportunity

metadata = MetaData()
sessions = Table(
    "demo_sessions",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("token_hash", String(64), unique=True),
    Column("expires_at", Float, nullable=False),
)
opportunities = Table(
    "opportunities",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("tenant_id", String(64), index=True),
    Column("request_key", String(100)),
    Column("request_hash", String(64)),
    Column("revision", Integer, nullable=False),
    Column("payload", JSON, nullable=False),
)
jobs = Table(
    "jobs",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("opportunity_id", String(64), index=True),
    Column("tenant_id", String(64), index=True),
    Column("kind", String(24), nullable=False, default="analysis"),
    Column("finding_id", String(64)),
    Column("request_key", String(100)),
    Column("request_revision", Integer),
    Column("state", String(20)),
    Column("stage", Integer, nullable=False, default=0),
    Column("attempts", Integer, default=0),
    Column("lease_until", Float, default=0),
    Column("lease_token", String(64)),
    Column("error", String(200)),
    Column("research_status", String(32)),
    Column("candidate_id", String(64)),
    Column("provider_calls", Integer, nullable=False, default=0),
)
issues = Table(
    "issues",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("opportunity_id", String(64), index=True),
    Column("tenant_id", String(64), index=True),
    Column("idempotency_key", String(100)),
    Column("request_revision", Integer),
    Column("snapshot", JSON),
    Column("client_file", LargeBinary),
    Column("internal_file", LargeBinary),
)
heartbeats = Table(
    "worker_heartbeats",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("seen_at", Float),
)
private_users = Table(
    "private_users",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("username", String(80), unique=True, nullable=False),
    Column("salt", String(64), nullable=False),
    Column("password_hash", String(128), nullable=False),
)
private_sessions = Table(
    "private_sessions",
    metadata,
    Column("token_hash", String(64), primary_key=True),
    Column("user_id", String(64), nullable=False, index=True),
    Column("expires_at", Float, nullable=False),
)
private_login_attempts = Table(
    "private_login_attempts",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("username", String(80), nullable=False, index=True),
    Column("created_at", Float, nullable=False),
)
private_projects = Table(
    "private_projects",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("encrypted_name", LargeBinary, nullable=False),
    Column("owner_id", String(64), nullable=False),
    Column("created_at", Float, nullable=False),
)
private_memberships = Table(
    "private_memberships",
    metadata,
    Column("project_id", String(64), primary_key=True),
    Column("user_id", String(64), primary_key=True),
    Column("role", String(20), nullable=False),
)
private_documents = Table(
    "private_documents",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("project_id", String(64), nullable=False, index=True),
    Column("encrypted_name", LargeBinary, nullable=False),
    Column("sha256", String(64), nullable=False),
    Column("encrypted_original", LargeBinary, nullable=False),
    Column("encrypted_text", LargeBinary, nullable=False),
    Column("extraction_status", String(20), nullable=False),
    Column("unprocessed", JSON, nullable=False),
    Column("created_at", Float, nullable=False),
)
private_events = Table(
    "private_events",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("actor_id", String(64), nullable=False),
    Column("action", String(40), nullable=False),
    Column("target_id", String(64), nullable=False),
    Column("created_at", Float, nullable=False),
)
private_questions = Table(
    "private_questions",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("project_id", String(64), nullable=False, index=True),
    Column("document_id", String(64), nullable=False),
    Column("document_sha256", String(64), nullable=False),
    Column("encrypted_excerpt", LargeBinary, nullable=False),
    Column("encrypted_question", LargeBinary, nullable=False),
    Column("encrypted_impact", LargeBinary, nullable=False),
    Column("revision", Integer, nullable=False),
    Column("state", String(20), nullable=False),
    Column("created_by", String(64), nullable=False),
    Column("approved_by", String(64)),
    Column("created_at", Float, nullable=False),
)
private_issues = Table(
    "private_issues",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("project_id", String(64), nullable=False, index=True),
    Column("number", Integer, nullable=False),
    Column("question_count", Integer, nullable=False),
    Column("encrypted_workbook", LargeBinary, nullable=False),
    Column("sha256", String(64), nullable=False),
    Column("issued_by", String(64), nullable=False),
    Column("created_at", Float, nullable=False),
)


def digest(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()


class Database:
    def __init__(self, url: str):
        self.engine = create_engine(
            url,
            connect_args={"check_same_thread": False, "timeout": 15}
            if url.startswith("sqlite")
            else {},
            pool_pre_ping=True,
        )
        if url.startswith("sqlite"):

            @event.listens_for(self.engine, "connect")
            def configure(connection: Any, _: Any) -> None:
                connection.execute("PRAGMA journal_mode=WAL")
                connection.execute("PRAGMA busy_timeout=15000")

    @contextmanager
    def transaction(self) -> Generator[Connection]:
        with self.engine.begin() as connection:
            yield connection


def load_opportunity(conn: Connection, tenant: str, opportunity_id: str) -> Opportunity:
    row = conn.execute(
        select(opportunities.c.payload).where(
            opportunities.c.id == opportunity_id, opportunities.c.tenant_id == tenant
        )
    ).first()
    if row is None:
        raise DomainError("Opportunity not found", 404)
    return Opportunity.model_validate(row.payload)


def save_opportunity(conn: Connection, tenant: str, obj: Opportunity) -> None:
    old_revision = obj.revision
    obj.revision += 1
    result = conn.execute(
        update(opportunities)
        .where(
            opportunities.c.id == obj.id,
            opportunities.c.tenant_id == tenant,
            opportunities.c.revision == old_revision,
        )
        .values(revision=obj.revision, payload=obj.model_dump(mode="json"))
    )
    if result.rowcount != 1:
        raise DomainError("The opportunity changed. Reload before trying again.")


def worker_ready(engine: Engine) -> bool:
    with engine.connect() as conn:
        return (
            conn.execute(
                select(heartbeats.c.id).where(heartbeats.c.seen_at > time.time() - 15)
            ).first()
            is not None
        )
