from datetime import date
from typing import Literal

from bidclarity.core.errors import DomainError
from bidclarity.core.values import fingerprint, now
from bidclarity.schemas.models import (
    Answer,
    AnswerCommand,
    Approval,
    ApproveCommand,
    AuditEvent,
    Clarification,
    ClientRow,
    Opportunity,
    Preview,
    ReviewCommand,
)


def event(obj: Opportunity, actor: str, action: str, entity: str, summary: str) -> None:
    obj.audit.append(
        AuditEvent(actor=actor, action=action, entity_id=entity, timestamp=now(), summary=summary)
    )


def question(obj: Opportunity, question_id: str) -> Clarification:
    item = next((q for q in obj.clarifications if q.id == question_id), None)
    if item is None:
        raise DomainError("Clarification not found", 404)
    return item


def check_revision(actual: int, expected: int) -> None:
    if actual != expected:
        raise DomainError("Revision conflict. Reload and review the current version.")


def evidence_digest(obj: Opportunity, item: Clarification) -> str:
    findings = [f for f in obj.findings if f.id in item.finding_ids]
    required = {f.requirement_id for f in findings}
    return fingerprint(
        {
            "findings": [f.model_dump() for f in findings],
            "requirements": [r.model_dump() for r in obj.requirements if r.id in required],
            "documents": [(d.id, d.content_hash) for d in obj.documents],
            "answers": [a.model_dump() for a in obj.answers if a.clarification_id == item.id],
            "guidance_candidates": [
                candidate.model_dump()
                for candidate in obj.guidance_candidates
                if candidate.finding_id in item.finding_ids
            ],
        }
    )


def archive_approval(item: Clarification) -> None:
    if item.approval:
        item.approval_history.append(item.approval.model_copy(deep=True))
        item.approval = None


def edit(obj: Opportunity, item: Clarification, command: ReviewCommand, actor: str) -> None:
    check_revision(item.revision, command.expected_revision)
    if command.owner not in obj.team_map.values():
        raise DomainError("Choose an owner from the opportunity team map", 422)
    archive_approval(item)
    item.question = command.question
    item.owner = command.owner
    item.rationale = command.rationale
    item.disposition = command.disposition
    item.revision += 1
    item.review_state = "in-review"
    pending_guidance = any(
        candidate.finding_id in item.finding_ids and candidate.state == "awaiting-review"
        for candidate in obj.guidance_candidates
    )
    item.freshness = "stale" if pending_guidance else "current"
    item.stale_reason = "Public guidance awaits review" if pending_guidance else None
    item.evidence_digest = evidence_digest(obj, item)
    event(obj, actor, "review-edited", item.id, "Revision updated; previous approval invalidated")


def approve(obj: Opportunity, item: Clarification, command: ApproveCommand, actor: str) -> None:
    check_revision(item.revision, command.expected_revision)
    if item.freshness != "current" or item.answer_state == "conflicting" or any(
        candidate.finding_id in item.finding_ids and candidate.state == "awaiting-review"
        for candidate in obj.guidance_candidates
    ):
        raise DomainError("Reassess stale or conflicting evidence before approval")
    if command.evidence_digest != item.evidence_digest:
        raise DomainError("Evidence changed. Reload before approval.")
    if item.approval and item.approval.revision == item.revision:
        return
    item.approval = Approval(
        actor=actor, revision=item.revision, evidence_digest=item.evidence_digest, approved_at=now()
    )
    item.review_state = "approved"
    event(obj, actor, "approved", item.id, f"Approved exact revision {item.revision}")


def eligible(item: Clarification) -> bool:
    return bool(
        item.disposition == "ask-client"
        and item.review_state == "approved"
        and item.freshness == "current"
        and item.answer_state != "conflicting"
        and item.approval
        and item.approval.revision == item.revision
        and item.approval.evidence_digest == item.evidence_digest
    )


def preview(obj: Opportunity) -> Preview:
    rows = []
    for item in obj.clarifications:
        if not eligible(item):
            continue
        finding_ids = set(item.finding_ids)
        req_ids = {f.requirement_id for f in obj.findings if f.id in finding_ids}
        refs = [
            f"{r.anchor.document_id} v{r.anchor.document_version}, line {r.anchor.line} ({r.id})"
            for r in obj.requirements
            if r.id in req_ids
        ]
        rows.append(
            ClientRow(reference=item.id, question=item.question, rfp_reference="; ".join(refs))
        )
    return Preview(
        opportunity_revision=obj.revision, rows=rows, excluded=len(obj.clarifications) - len(rows)
    )


def record_answer(
    obj: Opportunity, item: Clarification, command: AnswerCommand, actor: str
) -> None:
    check_revision(item.revision, command.expected_revision)
    try:
        date.fromisoformat(command.received_on)
    except ValueError as exc:
        raise DomainError("Invalid response date", 422) from exc
    if set(command.supplied_fields) - set(item.required_fields):
        raise DomainError("Answer fields must belong to this clarification", 422)
    if any(not value.strip() or len(value) > 1000 for value in command.supplied_fields.values()):
        raise DomainError("Supply nonempty answer values up to 1000 characters", 422)
    conflicting = command.conflicting or any(
        key in item.response_values and item.response_values[key] != value
        for key, value in command.supplied_fields.items()
    )
    combined = {**item.response_values, **command.supplied_fields}
    state: Literal["unanswered", "partial", "answered", "conflicting"] = (
        "conflicting"
        if conflicting
        else "answered"
        if set(item.required_fields) <= combined.keys()
        else "partial"
        if combined
        else "unanswered"
    )
    answer = Answer(
        id=f"answer-{len(obj.answers) + 1}",
        clarification_id=item.id,
        response=command.response,
        source=command.source,
        received_on=command.received_on,
        supplied_fields=command.supplied_fields,
        state=state,
        actor=actor,
    )
    obj.answers.append(answer)
    item.answer_state = answer.state
    if not conflicting:
        item.response_values = combined
    targets = obj.clarifications if obj.dependency_coverage == "uncertain" else [item]
    reason = (
        "Dependency coverage uncertain: opportunity-wide reassessment required"
        if obj.dependency_coverage == "uncertain"
        else "Client answer changed dependent evidence"
    )
    for target in targets:
        archive_approval(target)
        target.freshness = "stale"
        target.stale_reason = reason
        target.review_state = "in-review"
        target.revision += 1
        target.evidence_digest = evidence_digest(obj, target)
    target_ids = {target.id for target in targets}
    for decision in obj.decisions:
        if decision.clarification_id in target_ids:
            decision.freshness = "stale"
            decision.reason = reason
            decision.proposed_change = (
                "Specialist review required. Supplied fields: "
                + ", ".join(combined)
                + ". Still missing: "
                + (", ".join(sorted(set(item.required_fields) - combined.keys())) or "none")
            )
    event(obj, actor, "answer-recorded", item.id, f"{state}; {reason}; issued snapshots preserved")
