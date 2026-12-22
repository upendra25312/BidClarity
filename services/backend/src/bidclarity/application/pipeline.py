from bidclarity.core.errors import DomainError
from bidclarity.domain.review import evidence_digest
from bidclarity.integrations.fixtures import load_document, research_fixture, rules
from bidclarity.parsers.markdown import answers_for, extract
from bidclarity.schemas.models import Clarification, Decision, Finding, Opportunity

STAGES = (
    "validate",
    "extract",
    "reconcile",
    "search-complete-pack",
    "draft-fixture-findings",
    "validate-evidence",
    "awaiting-review",
)


def run_stage(obj: Opportunity, stage: str) -> None:
    if stage == "validate":
        if obj.sample_id != "harbor" or obj.policy != "synthetic-only; no paid calls":
            raise DomainError("Only the synthetic sample is supported")
        obj.documents = [load_document("rfp.md"), load_document("annexure.md")]
    elif stage == "extract":
        obj.requirements = extract(obj.documents[0])
    elif stage == "reconcile":
        # The annexure explicitly supplements NET-01. No date-based blanket override.
        for document in obj.documents:
            extract(document)
    elif stage == "search-complete-pack":
        obj.suppressed = []
        for rule in rules()["rules"]:
            values = answers_for(rule["requirement_id"], obj.documents)
            if set(rule["required_fields"]) <= values.keys():
                obj.suppressed.append(
                    f"{rule['requirement_id']}: answered in annexure.md; "
                    + ", ".join(f"{k}={v}" for k, v in values.items())
                )
    elif stage == "draft-fixture-findings":
        obj.findings, obj.clarifications, obj.decisions = [], [], []
        pack = rules()
        for rule in pack["rules"]:
            requirement = next(r for r in obj.requirements if r.id == rule["requirement_id"])
            requirement.domain = rule["domain"]
            values = answers_for(requirement.id, obj.documents)
            missing = [field for field in rule["required_fields"] if field not in values]
            if not missing:
                continue
            finding = Finding(
                id=f"F-{requirement.id}",
                requirement_id=requirement.id,
                requirement_revision=requirement.revision,
                rule_id=rule["id"],
                rule_version=pack["version"],
                title=rule["title"],
                missing_fields=missing,
                impact=rule["impact"],
                uncertainty="Deterministic synthetic fixture grammar only; no live reasoning or semantic validation.",
                search_scope=[d.id for d in obj.documents],
                evidence=[research_fixture()] if requirement.id == "DR-01" else [],
            )
            obj.findings.append(finding)
            item = Clarification(
                id=f"Q-{requirement.id}",
                finding_ids=[finding.id],
                question=rule["question"],
                owner=obj.team_map[rule["owner"]],
                contributors=[obj.team_map[role] for role in rule["contributors"]],
                rationale="INTERNAL: Missing bid input affects " + rule["impact"],
                evidence_digest="",
                required_fields=rule["required_fields"],
                response_values=values,
            )
            item.evidence_digest = evidence_digest(obj, item)
            obj.clarifications.append(item)
            obj.decisions.append(
                Decision(
                    id=f"D-{requirement.id}",
                    clarification_id=item.id,
                    text=f"Confirm scope before committing: {rule['impact']}",
                    owner=item.owner,
                )
            )
    elif stage == "validate-evidence":
        valid_rules = {rule["id"] for rule in rules()["rules"]}
        rule_version = rules()["version"]
        requirement_index = {requirement.id: requirement for requirement in obj.requirements}
        document_ids = {document.id for document in obj.documents}
        for requirement in obj.requirements:
            document = next(d for d in obj.documents if d.id == requirement.anchor.document_id)
            if (
                document.content.splitlines()[requirement.anchor.line - 1]
                != requirement.anchor.excerpt
            ):
                raise DomainError("Source anchor validation failed")
        for finding in obj.findings:
            referenced_requirement = requirement_index.get(finding.requirement_id)
            if (
                referenced_requirement is None
                or finding.requirement_revision != referenced_requirement.revision
                or finding.rule_id not in valid_rules
                or finding.rule_version != rule_version
                or set(finding.search_scope) != document_ids
            ):
                raise DomainError("Finding dependency validation failed")
            for evidence in finding.evidence:
                if evidence.mode != "recorded-public-guidance" or evidence != research_fixture():
                    raise DomainError("Recorded guidance does not match its approved fixture")
        if len({q.question for q in obj.clarifications}) != len(obj.clarifications):
            raise DomainError("Duplicate fixture questions")
    elif stage != "awaiting-review":
        raise DomainError("Unknown pipeline stage")
