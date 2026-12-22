import hashlib
import secrets
import time
from uuid import uuid4

from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.engine import Connection

from bidclarity.application.jobs import job_view
from bidclarity.application.public_guidance import validated_evidence
from bidclarity.core.errors import DomainError
from bidclarity.core.settings import Settings
from bidclarity.core.values import fingerprint, now
from bidclarity.domain import guidance, review
from bidclarity.exports.workbooks import client_workbook, internal_workbook
from bidclarity.integrations.fixtures import load_document
from bidclarity.integrations.learn import ResearchResult
from bidclarity.parsers.markdown import extract
from bidclarity.persistence.database import (
    Database,
    issues,
    jobs,
    load_opportunity,
    opportunities,
    save_opportunity,
    sessions,
)
from bidclarity.schemas.models import (
    AnswerCommand,
    ApproveCommand,
    CreateOpportunity,
    GuidanceRefreshCommand,
    GuidanceReviewCommand,
    IssueCommand,
    IssueInfo,
    Job,
    Opportunity,
    ReviewCommand,
    SessionInfo,
)


class Service:
    def __init__(self, db: Database, settings: Settings):
        self.db = db
        self.settings = settings

    def create_session(self) -> SessionInfo:
        token = secrets.token_urlsafe(32)
        expiry = time.time() + self.settings.session_ttl_seconds
        with self.db.transaction() as conn:
            expired = select(sessions.c.id).where(sessions.c.expires_at <= time.time())
            for table in (issues, jobs, opportunities):
                conn.execute(delete(table).where(table.c.tenant_id.in_(expired)))
            conn.execute(delete(sessions).where(sessions.c.expires_at <= time.time()))
            if (conn.scalar(select(func.count()).select_from(sessions)) or 0) >= 100:
                raise DomainError("Local fixture session capacity reached; wait for expiry", 429)
            conn.execute(
                insert(sessions).values(
                    id=str(uuid4()),
                    token_hash=hashlib.sha256(token.encode()).hexdigest(),
                    expires_at=expiry,
                )
            )
        return SessionInfo(token=token, expires_at=expiry)

    def authenticate(self, token: str) -> str:
        with self.db.transaction() as conn:
            tenant = conn.scalar(
                select(sessions.c.id).where(
                    sessions.c.token_hash == hashlib.sha256(token.encode()).hexdigest(),
                    sessions.c.expires_at > time.time(),
                )
            )
            if not tenant:
                raise DomainError("Synthetic session expired or invalid. Start a new session.", 401)
            return str(tenant)

    def create(self, tenant: str, command: CreateOpportunity) -> Opportunity:
        with self.db.transaction() as conn:
            existing = (
                conn.execute(
                    select(opportunities).where(
                        opportunities.c.tenant_id == tenant,
                        opportunities.c.request_key == command.idempotency_key,
                    )
                )
                .mappings()
                .first()
            )
            request_hash = fingerprint(command.model_dump())
            if existing:
                if existing["request_hash"] != request_hash:
                    raise DomainError("Creation key already used for different inputs")
                return Opportunity.model_validate(existing["payload"])
            if (
                conn.scalar(
                    select(func.count())
                    .select_from(opportunities)
                    .where(opportunities.c.tenant_id == tenant)
                )
                or 0
            ) >= 10:
                raise DomainError("Synthetic opportunity limit reached", 429)
            obj = Opportunity(
                id=str(uuid4()),
                name=command.name,
                sample_id=command.sample_id,
                deadline=command.deadline,
                timezone=command.timezone,
                scope=command.scope,
            )
            obj.job_id = str(uuid4())
            review.event(
                obj, tenant, "created", obj.id, "Server-controlled synthetic sample queued"
            )
            conn.execute(
                insert(opportunities).values(
                    id=obj.id,
                    tenant_id=tenant,
                    request_key=command.idempotency_key,
                    request_hash=request_hash,
                    revision=obj.revision,
                    payload=obj.model_dump(mode="json"),
                )
            )
            conn.execute(
                insert(jobs).values(
                    id=obj.job_id,
                    opportunity_id=obj.id,
                    tenant_id=tenant,
                    state="queued",
                    stage=0,
                    attempts=0,
                    lease_until=0,
                )
            )
        return obj

    def list_opportunities(self, tenant: str) -> list[Opportunity]:
        with self.db.transaction() as conn:
            rows = conn.execute(
                select(opportunities.c.payload).where(opportunities.c.tenant_id == tenant)
            )
            return [Opportunity.model_validate(row.payload) for row in rows]

    def get(self, tenant: str, opportunity_id: str) -> Opportunity:
        with self.db.transaction() as conn:
            return load_opportunity(conn, tenant, opportunity_id)

    def get_job(self, tenant: str, opportunity_id: str, job_id: str) -> Job:
        with self.db.transaction() as conn:
            load_opportunity(conn, tenant, opportunity_id)
            row = (
                conn.execute(
                    select(jobs).where(
                        jobs.c.id == job_id,
                        jobs.c.tenant_id == tenant,
                        jobs.c.opportunity_id == opportunity_id,
                    )
                )
                .mappings()
                .first()
            )
            if row is None:
                raise DomainError("Job not found", 404)
            return job_view(dict(row))

    def cancel_job(self, tenant: str, opportunity_id: str, job_id: str) -> Job:
        with self.db.transaction() as conn:
            load_opportunity(conn, tenant, opportunity_id)
            result = conn.execute(
                update(jobs)
                .where(
                    jobs.c.id == job_id,
                    jobs.c.tenant_id == tenant,
                    jobs.c.opportunity_id == opportunity_id,
                    jobs.c.state.in_(["queued", "running"]),
                )
                .values(state="cancelled", lease_token=None, lease_until=0)
            )
            if result.rowcount != 1:
                raise DomainError("Job is absent or no longer cancellable")
        return self.get_job(tenant, opportunity_id, job_id)

    def mutate(
        self,
        tenant: str,
        opportunity_id: str,
        question_id: str,
        command: ReviewCommand | ApproveCommand | AnswerCommand,
    ) -> Opportunity:
        with self.db.transaction() as conn:
            obj = load_opportunity(conn, tenant, opportunity_id)
            self.require_completed(conn, tenant, obj)
            item = review.question(obj, question_id)
            if isinstance(command, ReviewCommand):
                review.edit(obj, item, command, tenant)
            elif isinstance(command, ApproveCommand):
                review.approve(obj, item, command, tenant)
            else:
                review.record_answer(obj, item, command, tenant)
            save_opportunity(conn, tenant, obj)
        return obj

    def stage_guidance(
        self, tenant: str, opportunity_id: str, finding_id: str, result: ResearchResult
    ) -> Opportunity:
        """Server-only entrypoint for a verified public adapter result."""
        evidence = validated_evidence(result, self.settings)
        with self.db.transaction() as conn:
            obj = load_opportunity(conn, tenant, opportunity_id)
            self.require_completed(conn, tenant, obj)
            before = len(obj.guidance_candidates)
            guidance.stage(obj, finding_id, evidence, "public-research-adapter")
            if len(obj.guidance_candidates) != before:
                save_opportunity(conn, tenant, obj)
        return obj

    def request_guidance_refresh(
        self,
        tenant: str,
        opportunity_id: str,
        finding_id: str,
        command: GuidanceRefreshCommand,
    ) -> Job:
        """Explicit, bounded public research; no document text enters the job."""
        with self.db.transaction() as conn:
            obj = load_opportunity(conn, tenant, opportunity_id)
            self.require_completed(conn, tenant, obj)
            existing = (
                conn.execute(
                    select(jobs).where(
                        jobs.c.tenant_id == tenant,
                        jobs.c.opportunity_id == opportunity_id,
                        jobs.c.kind == "guidance-refresh",
                        jobs.c.request_key == command.idempotency_key,
                    )
                )
                .mappings()
                .first()
            )
            if existing:
                if (
                    existing["finding_id"] != finding_id
                    or existing["request_revision"] != command.expected_revision
                ):
                    raise DomainError("Refresh key already used for different inputs")
                return job_view(dict(existing))
            review.check_revision(obj.revision, command.expected_revision)
            finding = next((item for item in obj.findings if item.id == finding_id), None)
            if finding is None:
                raise DomainError("Finding not found", 404)
            if finding.rule_id != "recovery-targets":
                raise DomainError("This finding has no registered public research topic", 422)
            if any(
                candidate.finding_id == finding_id and candidate.state == "awaiting-review"
                for candidate in obj.guidance_candidates
            ):
                raise DomainError("Review pending public guidance before refreshing again")
            active = conn.scalar(
                select(func.count()).select_from(jobs).where(
                    jobs.c.tenant_id == tenant,
                    jobs.c.opportunity_id == opportunity_id,
                    jobs.c.kind == "guidance-refresh",
                    jobs.c.state.in_(["queued", "running"]),
                )
            )
            if active:
                raise DomainError("A public guidance refresh is already active")
            count = conn.scalar(
                select(func.count()).select_from(jobs).where(
                    jobs.c.tenant_id == tenant,
                    jobs.c.opportunity_id == opportunity_id,
                    jobs.c.kind == "guidance-refresh",
                )
            )
            if count and count >= 10:
                raise DomainError("Synthetic public refresh limit reached", 429)
            job_id = str(uuid4())
            obj.guidance_job_id = job_id
            review.event(obj, tenant, "guidance-refresh-requested", finding_id, "Fixed public topic queued")
            save_opportunity(conn, tenant, obj)
            conn.execute(
                insert(jobs).values(
                    id=job_id,
                    opportunity_id=opportunity_id,
                    tenant_id=tenant,
                    kind="guidance-refresh",
                    finding_id=finding_id,
                    request_key=command.idempotency_key,
                    request_revision=command.expected_revision,
                    state="queued",
                    stage=0,
                    attempts=0,
                    lease_until=0,
                    provider_calls=0,
                )
            )
            return Job(
                id=job_id,
                opportunity_id=opportunity_id,
                finding_id=finding_id,
                kind="guidance-refresh",
                state="queued",
                stage="refresh-public-guidance",
                completed_stages=[],
                attempts=0,
                mode="live-mcp",
            )

    def review_guidance(
        self, tenant: str, opportunity_id: str, candidate_id: str, command: GuidanceReviewCommand
    ) -> Opportunity:
        with self.db.transaction() as conn:
            obj = load_opportunity(conn, tenant, opportunity_id)
            self.require_completed(conn, tenant, obj)
            guidance.decide(
                obj, candidate_id, command.expected_revision, command.accept, command.note, tenant
            )
            save_opportunity(conn, tenant, obj)
        return obj

    def issue(self, tenant: str, opportunity_id: str, command: IssueCommand) -> IssueInfo:
        with self.db.transaction() as conn:
            obj = load_opportunity(conn, tenant, opportunity_id)
            old = (
                conn.execute(
                    select(issues).where(
                        issues.c.opportunity_id == opportunity_id,
                        issues.c.tenant_id == tenant,
                        issues.c.idempotency_key == command.idempotency_key,
                    )
                )
                .mappings()
                .first()
            )
            if old:
                if old["request_revision"] != command.expected_revision:
                    raise DomainError("Idempotency key already used for another revision")
                return IssueInfo.model_validate(old["snapshot"]["info"])
            review.check_revision(obj.revision, command.expected_revision)
            self.require_completed(conn, tenant, obj)
            client = review.preview(obj)
            if not client.rows:
                raise DomainError("No current approved ask-client questions are eligible")
            number = len(obj.issues) + 1
            info = IssueInfo(
                id=str(uuid4()),
                number=number,
                created_at=now(),
                question_count=len(client.rows),
                snapshot_hash=fingerprint(obj.model_dump(mode="json")),
            )
            conn.execute(
                insert(issues).values(
                    id=info.id,
                    opportunity_id=obj.id,
                    tenant_id=tenant,
                    idempotency_key=command.idempotency_key,
                    request_revision=command.expected_revision,
                    snapshot={
                        "info": info.model_dump(),
                        "opportunity": obj.model_dump(mode="json"),
                    },
                    client_file=client_workbook(client),
                    internal_file=internal_workbook(obj),
                )
            )
            obj.issues.append(info)
            review.event(obj, tenant, "issue-created", info.id, f"Immutable issue {number}")
            save_opportunity(conn, tenant, obj)
            return info

    def download(
        self, tenant: str, opportunity_id: str, issue_id: str, audience: str
    ) -> tuple[bytes, int]:
        with self.db.transaction() as conn:
            load_opportunity(conn, tenant, opportunity_id)
            row = (
                conn.execute(
                    select(issues).where(
                        issues.c.id == issue_id,
                        issues.c.tenant_id == tenant,
                        issues.c.opportunity_id == opportunity_id,
                    )
                )
                .mappings()
                .first()
            )
            if row is None:
                raise DomainError("Issue not found", 404)
            return bytes(row[f"{audience}_file"]), row["snapshot"]["info"]["number"]

    def amend(self, tenant: str, opportunity_id: str, expected_revision: int) -> Opportunity:
        with self.db.transaction() as conn:
            obj = load_opportunity(conn, tenant, opportunity_id)
            self.require_completed(conn, tenant, obj)
            review.check_revision(obj.revision, expected_revision)
            if not obj.clarifications:
                raise DomainError("Complete the sample analysis first")
            if any(d.id == "amendment.md" for d in obj.documents):
                raise DomainError("The sample amendment was already applied")
            document = load_document("amendment.md")
            replacement = extract(document)[0]
            previous = next(r for r in obj.requirements if r.id == "DR-01")
            obj.requirement_history.append(previous.model_copy(deep=True))
            replacement.revision = previous.revision + 1
            replacement.domain = previous.domain
            obj.documents.append(document)
            obj.requirements = [replacement if r.id == "DR-01" else r for r in obj.requirements]
            # Historical requirement remains in the audit's immutable issued snapshot/original document.
            for finding in obj.findings:
                if finding.requirement_id == "DR-01":
                    finding.requirement_revision = replacement.revision
                    finding.missing_fields = ["rpo", "recovery_location"]
                    finding.search_scope.append(document.id)
            item = review.question(obj, "Q-DR-01")
            review.archive_approval(item)
            item.revision += 1
            item.review_state = "in-review"
            item.freshness = "stale"
            item.stale_reason = "Addendum explicitly supersedes DR-01; other clauses unchanged"
            item.response_values["rto"] = "4 hours"
            item.evidence_digest = review.evidence_digest(obj, item)
            for decision in obj.decisions:
                if decision.clarification_id == item.id:
                    decision.freshness = "stale"
                    decision.reason = item.stale_reason
                    decision.proposed_change = (
                        "Review four-hour RTO; RPO and location still unresolved"
                    )
            review.event(obj, tenant, "amendment-applied", "DR-01", item.stale_reason)
            save_opportunity(conn, tenant, obj)
            return obj

    @staticmethod
    def require_completed(conn: Connection, tenant: str, obj: Opportunity) -> None:
        state = conn.scalar(
            select(jobs.c.state).where(
                jobs.c.id == obj.job_id, jobs.c.tenant_id == tenant, jobs.c.opportunity_id == obj.id
            )
        )
        if state != "completed":
            raise DomainError("Analysis must finish evidence validation before review or issue")
