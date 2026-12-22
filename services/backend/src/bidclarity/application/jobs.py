import asyncio
import time
from uuid import uuid4

from sqlalchemy import and_, insert, or_, select, update

from bidclarity.application.pipeline import STAGES, run_stage
from bidclarity.application.public_guidance import validated_evidence
from bidclarity.core.errors import DomainError
from bidclarity.core.settings import Settings
from bidclarity.domain import guidance
from bidclarity.integrations.learn import research
from bidclarity.persistence.database import (
    Database,
    heartbeats,
    jobs,
    load_opportunity,
    save_opportunity,
    sessions,
)
from bidclarity.schemas.models import Job


def job_view(row: dict) -> Job:
    if row["kind"] == "guidance-refresh":
        return Job(
            id=row["id"],
            opportunity_id=row["opportunity_id"],
            finding_id=row["finding_id"],
            kind="guidance-refresh",
            state=row["state"],
            stage="refresh-public-guidance",
            completed_stages=["refresh-public-guidance"] if row["state"] == "completed" else [],
            attempts=row["attempts"],
            error=row["error"],
            mode="live-mcp",
            provider_calls=row["provider_calls"],
            research_status=row["research_status"],
            candidate_id=row["candidate_id"],
        )
    index = min(row["stage"], len(STAGES))
    return Job(
        id=row["id"],
        opportunity_id=row["opportunity_id"],
        state=row["state"],
        stage=STAGES[index] if index < len(STAGES) else "awaiting-review",
        completed_stages=list(STAGES[:index]),
        attempts=row["attempts"],
        error=row["error"],
    )


def tick(db: Database, settings: Settings | None = None) -> bool:
    """One bounded stage. Lease token fences late workers and concurrent cancellation."""
    with db.transaction() as conn:
        heartbeat = conn.execute(
            update(heartbeats)
            .where(heartbeats.c.id == "fixture-worker")
            .values(seen_at=time.time())
        )
        if not heartbeat.rowcount:
            conn.execute(insert(heartbeats).values(id="fixture-worker", seen_at=time.time()))
        expired = and_(jobs.c.state == "running", jobs.c.lease_until < time.time())
        conn.execute(
            update(jobs)
            .where(expired, jobs.c.attempts >= 3)
            .values(state="failed", error="Lease recovery limit reached")
        )
        row = (
            conn.execute(
                select(jobs)
                .where(or_(jobs.c.state == "queued", and_(expired, jobs.c.attempts < 3)))
                .order_by(jobs.c.id)
                .limit(1)
            )
            .mappings()
            .first()
        )
        if row is None:
            return False
        token = str(uuid4())
        result = conn.execute(
            update(jobs)
            .where(
                jobs.c.id == row["id"],
                jobs.c.state == row["state"],
                jobs.c.lease_until == row["lease_until"],
            )
            .values(
                state="running",
                lease_token=token,
                lease_until=time.time() + 60,
                attempts=row["attempts"] + 1,
            )
        )
        if result.rowcount != 1:
            return False
        job = dict(row)
    if job["kind"] == "guidance-refresh":
        run_guidance_refresh(db, job, token, settings or Settings())
        return True
    try:
        with db.transaction() as conn:
            active = conn.execute(
                select(sessions.c.id).where(
                    sessions.c.id == job["tenant_id"], sessions.c.expires_at > time.time()
                )
            ).first()
            if not active:
                raise DomainError("Synthetic session expired")
            obj = load_opportunity(conn, job["tenant_id"], job["opportunity_id"])
            run_stage(obj, STAGES[job["stage"]])
            save_opportunity(conn, job["tenant_id"], obj)
            next_stage = job["stage"] + 1
            result = conn.execute(
                update(jobs)
                .where(
                    jobs.c.id == job["id"],
                    jobs.c.lease_token == token,
                    jobs.c.state == "running",
                    jobs.c.lease_until > time.time(),
                )
                .values(
                    stage=next_stage,
                    state="completed" if next_stage == len(STAGES) else "queued",
                    lease_until=0,
                    lease_token=None,
                    attempts=0,
                )
            )
            if result.rowcount != 1:
                raise DomainError("Job lease changed; stage transaction rolled back")
    except Exception:
        # Persist a safe error category, never document content or connection strings.
        with db.transaction() as conn:
            conn.execute(
                update(jobs)
                .where(
                    jobs.c.id == job["id"], jobs.c.lease_token == token, jobs.c.state == "running"
                )
                .values(
                    state="failed",
                    error="Stage failed; inspect local checks before retrying",
                    lease_until=0,
                )
            )
    return True


def run_guidance_refresh(db: Database, job: dict, token: str, settings: Settings) -> None:
    """One opt-in public fetch. Final lease and revision checks fence late results."""
    try:
        with db.transaction() as conn:
            active = conn.execute(
                select(sessions.c.id).where(
                    sessions.c.id == job["tenant_id"], sessions.c.expires_at > time.time()
                )
            ).first()
            if not active:
                raise DomainError("Synthetic session expired")
            obj = load_opportunity(conn, job["tenant_id"], job["opportunity_id"])
            if obj.revision != job["request_revision"] + 1:
                raise DomainError("Refresh request is stale")
        # The adapter accepts a registered topic only; it receives no opportunity data.
        result = asyncio.run(research("recovery-objectives", live=True, refresh=True))
        with db.transaction() as conn:
            lease = conn.execute(
                select(jobs.c.id).where(
                    jobs.c.id == job["id"],
                    jobs.c.tenant_id == job["tenant_id"],
                    jobs.c.opportunity_id == job["opportunity_id"],
                    jobs.c.lease_token == token,
                    jobs.c.state == "running",
                    jobs.c.lease_until > time.time(),
                )
            ).first()
            if not lease:
                raise DomainError("Refresh lease changed")
            active = conn.execute(
                select(sessions.c.id).where(
                    sessions.c.id == job["tenant_id"], sessions.c.expires_at > time.time()
                )
            ).first()
            if not active:
                raise DomainError("Synthetic session expired")
            obj = load_opportunity(conn, job["tenant_id"], job["opportunity_id"])
            if obj.revision != job["request_revision"] + 1:
                raise DomainError("Refresh request is stale")
            candidate_id = None
            if result.status == "source-validated":
                evidence = validated_evidence(result, settings)
                before = len(obj.guidance_candidates)
                candidate = guidance.stage(
                    obj, job["finding_id"], evidence, "public-research-worker"
                )
                candidate_id = candidate.id
                if len(obj.guidance_candidates) != before:
                    save_opportunity(conn, job["tenant_id"], obj)
            updated = conn.execute(
                update(jobs)
                .where(jobs.c.id == job["id"], jobs.c.lease_token == token, jobs.c.state == "running")
                .values(
                    state="completed",
                    research_status=result.status,
                    candidate_id=candidate_id,
                    provider_calls=result.tool_calls,
                    error=("Public guidance was unavailable" if result.status == "unavailable" else
                           "Expected public guidance was incomplete" if result.status == "partial" else None),
                    lease_until=0,
                    lease_token=None,
                )
            )
            if updated.rowcount != 1:
                raise DomainError("Refresh lease changed")
    except Exception:
        # Error details from public tools and documents never enter job output.
        with db.transaction() as conn:
            conn.execute(
                update(jobs)
                .where(jobs.c.id == job["id"], jobs.c.lease_token == token, jobs.c.state == "running")
                .values(
                    state="failed",
                    error="Public refresh failed or its opportunity changed",
                    lease_until=0,
                    lease_token=None,
                )
            )
