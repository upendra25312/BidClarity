"""Canonical contracts. The browser types are generated from these models."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_serialization_defaults_required=True)


class SessionInfo(Model):
    token: str
    expires_at: float
    mode: Literal["local_fixture"] = "local_fixture"


class Sample(Model):
    id: str
    title: str
    description: str
    mode: Literal["fixture"] = "fixture"


class PrivateLoginCommand(Model):
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=1, max_length=256)


class PrivateSessionInfo(Model):
    token: str
    expires_at: float
    mode: Literal["local_private"] = "local_private"


class PrivateProjectCreate(Model):
    name: str = Field(min_length=1, max_length=120)


class PrivateProject(Model):
    id: str
    name: str
    role: Literal["owner", "member"]


class PrivateMemberAdd(Model):
    username: str


class PrivateDocumentInfo(Model):
    id: str
    name: str
    sha256: str
    extraction_status: Literal["completed", "partial"]
    unprocessed: list[str]


class PrivateDocumentDetail(PrivateDocumentInfo):
    text: str


class PrivateHealth(Model):
    mode: Literal["local_private"] = "local_private"
    model_calls: Literal[False] = False


class PrivateQuestionCreate(Model):
    document_id: str
    excerpt: str = Field(min_length=12, max_length=800)
    question: str = Field(min_length=15, max_length=2000)
    impact: str = Field(min_length=5, max_length=500)


class PrivateQuestionEdit(Model):
    expected_revision: int = Field(ge=1)
    question: str = Field(min_length=15, max_length=2000)
    impact: str = Field(min_length=5, max_length=500)


class PrivateQuestionApproval(Model):
    expected_revision: int = Field(ge=1)


class PrivateQuestion(Model):
    id: str
    document_id: str
    document_sha256: str
    excerpt: str
    question: str
    impact: str
    revision: int
    state: Literal["draft", "approved", "stale"]


class PrivateIssue(Model):
    id: str
    number: int
    sha256: str
    question_count: int


class PrivateClientRow(Model):
    reference: str
    question: str
    source_document: str


class PrivateIssuePreview(Model):
    digest: str
    rows: list[PrivateClientRow]


class PrivateIssueCommand(Model):
    preview_digest: str = Field(pattern=r"^[0-9a-f]{64}$")


class CreateOpportunity(Model):
    idempotency_key: str = Field(min_length=8, max_length=100)
    name: str = Field(min_length=1, max_length=120)
    sample_id: Literal["harbor"] = "harbor"
    stage: Literal["bid"] = "bid"
    deadline: str = "2027-01-15T17:00:00+05:30"
    timezone: Literal["Asia/Kolkata", "UTC"] = "Asia/Kolkata"
    scope: str = Field(default="Platform, networking, AI/data and operations", max_length=500)


class Anchor(Model):
    document_id: str
    document_version: int
    content_hash: str
    line: int
    excerpt: str


class Document(Model):
    id: str
    name: str
    version: int = 1
    content_hash: str
    authority: str
    content: str
    extraction_status: Literal["completed", "partial"] = "completed"
    unprocessed: list[str] = Field(default_factory=list)


class Requirement(Model):
    id: str
    revision: int = 1
    text: str
    domain: str
    kind: Literal["explicit", "inferred"] = "explicit"
    stage: Literal["bid", "design"] = "bid"
    anchor: Anchor


class Evidence(Model):
    id: str
    kind: Literal["microsoft-guidance", "client-requirement"]
    mode: Literal["recorded-public-guidance", "fixture", "live-mcp"]
    url: str | None = None
    title: str
    retrieved_at: str
    section: str
    excerpt: str
    claim: str
    review_status: Literal["unverified-runtime", "source-validated"]
    source_hash: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")


class GuidanceCandidate(Model):
    id: str
    finding_id: str
    evidence: Evidence
    state: Literal["awaiting-review", "accepted", "rejected"] = "awaiting-review"
    staged_at: str
    reviewed_by: str | None = None
    reviewed_at: str | None = None
    review_note: str | None = None


class Finding(Model):
    id: str
    requirement_id: str
    requirement_revision: int
    rule_id: str
    rule_version: str
    title: str
    missing_fields: list[str]
    impact: str
    uncertainty: str
    search_scope: list[str]
    evidence: list[Evidence] = Field(default_factory=list)
    evidence_history: list[Evidence] = Field(default_factory=list)


class Approval(Model):
    actor: str
    revision: int
    evidence_digest: str
    approved_at: str


Disposition = Literal["ask-client", "internal-decision", "assume", "defer", "dismiss"]


class Clarification(Model):
    id: str
    finding_ids: list[str]
    revision: int = 1
    question: str
    owner: str
    contributors: list[str]
    rationale: str
    priority: Literal["high", "medium"] = "high"
    disposition: Disposition = "ask-client"
    review_state: Literal["draft", "in-review", "approved", "rejected"] = "in-review"
    answer_state: Literal["unanswered", "partial", "answered", "conflicting"] = "unanswered"
    freshness: Literal["current", "stale"] = "current"
    stale_reason: str | None = None
    evidence_digest: str
    approval: Approval | None = None
    approval_history: list[Approval] = Field(default_factory=list)
    required_fields: list[str]
    response_values: dict[str, str] = Field(default_factory=dict)


class Decision(Model):
    id: str
    clarification_id: str
    text: str
    owner: str
    freshness: Literal["current", "stale"] = "current"
    status: Literal["proposed", "accepted"] = "proposed"
    reason: str | None = None
    proposed_change: str | None = None


class Answer(Model):
    id: str
    clarification_id: str
    response: str
    source: str
    received_on: str
    supplied_fields: dict[str, str]
    state: Literal["unanswered", "partial", "answered", "conflicting"]
    actor: str


class AuditEvent(Model):
    actor: str
    action: str
    entity_id: str
    timestamp: str
    summary: str


class IssueInfo(Model):
    id: str
    number: int
    created_at: str
    question_count: int
    snapshot_hash: str


class Opportunity(Model):
    id: str
    name: str
    revision: int = 1
    sample_id: str = "harbor"
    stage: str = "bid"
    deadline: str
    timezone: str
    scope: str
    mode: Literal["fixture"] = "fixture"
    policy: Literal["synthetic-only; no paid calls"] = "synthetic-only; no paid calls"
    team_map: dict[str, str] = Field(
        default_factory=lambda: {
            "lead": "Lead architect",
            "network": "Network specialist",
            "data": "Data specialist",
            "operations": "Operations lead",
        }
    )
    documents: list[Document] = Field(default_factory=list)
    requirements: list[Requirement] = Field(default_factory=list)
    requirement_history: list[Requirement] = Field(default_factory=list)
    findings: list[Finding] = Field(default_factory=list)
    guidance_candidates: list[GuidanceCandidate] = Field(default_factory=list)
    clarifications: list[Clarification] = Field(default_factory=list)
    decisions: list[Decision] = Field(default_factory=list)
    answers: list[Answer] = Field(default_factory=list)
    issues: list[IssueInfo] = Field(default_factory=list)
    audit: list[AuditEvent] = Field(default_factory=list)
    suppressed: list[str] = Field(default_factory=list)
    job_id: str | None = None
    guidance_job_id: str | None = None
    dependency_coverage: Literal["complete-fixture", "uncertain"] = "complete-fixture"


class RevisionCommand(Model):
    expected_revision: int = Field(ge=1)


class ReviewCommand(RevisionCommand):
    question: str = Field(min_length=5, max_length=2000)
    owner: str = Field(min_length=1, max_length=100)
    rationale: str = Field(min_length=1, max_length=2000)
    disposition: Disposition


class ApproveCommand(RevisionCommand):
    evidence_digest: str


class AnswerCommand(RevisionCommand):
    response: str = Field(min_length=1, max_length=4000)
    source: str = Field(min_length=1, max_length=200)
    received_on: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    supplied_fields: dict[str, str] = Field(max_length=10)
    conflicting: bool = False


class IssueCommand(RevisionCommand):
    idempotency_key: str = Field(min_length=8, max_length=100)


class GuidanceReviewCommand(RevisionCommand):
    accept: bool
    note: str = Field(min_length=5, max_length=1000)


class GuidanceRefreshCommand(RevisionCommand):
    idempotency_key: str = Field(min_length=8, max_length=100)


class ClientRow(Model):
    reference: str
    question: str
    rfp_reference: str
    response: str = ""
    response_date: str = ""


class Preview(Model):
    opportunity_revision: int
    rows: list[ClientRow]
    excluded: int


class Job(Model):
    id: str
    opportunity_id: str
    finding_id: str | None = None
    kind: Literal["analysis", "guidance-refresh"] = "analysis"
    state: Literal["queued", "running", "completed", "failed", "cancelled"]
    stage: str
    completed_stages: list[str]
    attempts: int
    error: str | None = None
    mode: Literal["fixture", "live-mcp"] = "fixture"
    provider_calls: int = 0
    tokens: int = 0
    research_status: Literal["source-validated", "partial", "unavailable"] | None = None
    candidate_id: str | None = None


class Health(Model):
    status: Literal["ok"] = "ok"
    mode: Literal["fixture"] = "fixture"
    database: str
    worker_ready: bool
    live_model: Literal["disabled"] = "disabled"
    live_mcp: Literal["not-used-in-fixture-runs"] = "not-used-in-fixture-runs"
