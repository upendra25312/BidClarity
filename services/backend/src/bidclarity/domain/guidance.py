"""Review boundary for public guidance candidates; no provider calls here."""

from uuid import uuid4

from bidclarity.core.errors import DomainError
from bidclarity.core.values import now
from bidclarity.domain import review
from bidclarity.schemas.models import Evidence, GuidanceCandidate, Opportunity


def stage(obj: Opportunity, finding_id: str, evidence: Evidence, actor: str) -> GuidanceCandidate:
    if (
        evidence.kind != "microsoft-guidance"
        or evidence.mode != "live-mcp"
        or evidence.review_status != "source-validated"
        or not evidence.source_hash
        or not evidence.url
    ):
        raise DomainError("Only source-validated public guidance may be staged", 422)
    finding = next((item for item in obj.findings if item.id == finding_id), None)
    if finding is None:
        raise DomainError("Finding not found", 404)
    if finding.rule_id != "recovery-targets":
        raise DomainError("This finding has no registered public research topic", 422)
    existing = next(
        (
            candidate for candidate in obj.guidance_candidates
            if candidate.finding_id == finding_id
            and candidate.evidence.source_hash == evidence.source_hash
            and candidate.state in {"awaiting-review", "accepted"}
        ),
        None,
    )
    if existing:
        return existing
    candidate = GuidanceCandidate(
        id=f"guidance-{uuid4()}",
        finding_id=finding_id,
        evidence=evidence,
        staged_at=now(),
    )
    obj.guidance_candidates.append(candidate)
    affected = [item for item in obj.clarifications if finding_id in item.finding_ids]
    reason = "Public guidance changed; reviewer applicability decision required"
    for item in affected:
        review.archive_approval(item)
        item.revision += 1
        item.review_state = "in-review"
        item.freshness = "stale"
        item.stale_reason = reason
        item.evidence_digest = review.evidence_digest(obj, item)
    for decision in obj.decisions:
        if decision.clarification_id in {item.id for item in affected}:
            decision.freshness = "stale"
            decision.reason = reason
            decision.proposed_change = "Review current guidance and bid applicability before accepting scope"
    review.event(obj, actor, "guidance-staged", candidate.id, reason)
    return candidate


def decide(
    obj: Opportunity,
    candidate_id: str,
    expected_revision: int,
    accept: bool,
    note: str,
    actor: str,
) -> GuidanceCandidate:
    review.check_revision(obj.revision, expected_revision)
    candidate = next((item for item in obj.guidance_candidates if item.id == candidate_id), None)
    if candidate is None:
        raise DomainError("Guidance candidate not found", 404)
    if candidate.state != "awaiting-review":
        raise DomainError("Guidance candidate was already reviewed")
    if len(note.strip()) < 5:
        raise DomainError("Record an applicability reason", 422)
    finding = next((item for item in obj.findings if item.id == candidate.finding_id), None)
    if finding is None:
        raise DomainError("Finding not found", 404)
    if accept:
        retained = [item for item in finding.evidence if item.kind != "microsoft-guidance"]
        finding.evidence_history.extend(
            item.model_copy(deep=True) for item in finding.evidence if item.kind == "microsoft-guidance"
        )
        finding.evidence = [*retained, candidate.evidence.model_copy(deep=True)]
    candidate.state = "accepted" if accept else "rejected"
    candidate.reviewed_by = actor
    candidate.reviewed_at = now()
    candidate.review_note = note
    for item in obj.clarifications:
        if candidate.finding_id in item.finding_ids:
            item.evidence_digest = review.evidence_digest(obj, item)
    review.event(
        obj,
        actor,
        "guidance-accepted" if accept else "guidance-rejected",
        candidate.id,
        "Reviewer decision recorded; dependent clarifications remain stale",
    )
    return candidate
