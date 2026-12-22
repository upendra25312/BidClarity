from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, Request, Response

from bidclarity.application.service import Service
from bidclarity.core.errors import DomainError
from bidclarity.domain.review import preview
from bidclarity.persistence.database import worker_ready
from bidclarity.schemas.models import (
    AnswerCommand,
    ApproveCommand,
    CreateOpportunity,
    Document,
    GuidanceRefreshCommand,
    GuidanceReviewCommand,
    Health,
    IssueCommand,
    IssueInfo,
    Job,
    Opportunity,
    Preview,
    ReviewCommand,
    RevisionCommand,
    Sample,
    SessionInfo,
)

router = APIRouter(prefix="/api/v1")


def service(request: Request) -> Service:
    return request.app.state.service


ServiceDep = Annotated[Service, Depends(service)]


def tenant(svc: ServiceDep, authorization: Annotated[str | None, Header()] = None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise DomainError("A synthetic session is required", 401)
    return svc.authenticate(authorization[7:])


TenantDep = Annotated[str, Depends(tenant)]


@router.get("/health", response_model=Health)
def health(svc: ServiceDep) -> Health:
    return Health(database=svc.db.engine.dialect.name, worker_ready=worker_ready(svc.db.engine))


@router.post("/sessions", response_model=SessionInfo, status_code=201)
def create_session(svc: ServiceDep) -> SessionInfo:
    return svc.create_session()


@router.get("/samples", response_model=list[Sample])
def samples() -> list[Sample]:
    return [
        Sample(
            id="harbor",
            title="Harbor platform & AI",
            description="Synthetic RFP + network annexure. Recovery, AI data and operational ownership gaps.",
        )
    ]


@router.get("/opportunities", response_model=list[Opportunity])
def list_opportunities(svc: ServiceDep, actor: TenantDep) -> list[Opportunity]:
    return svc.list_opportunities(actor)


@router.post("/opportunities", response_model=Opportunity, status_code=201)
def create_opportunity(body: CreateOpportunity, svc: ServiceDep, actor: TenantDep) -> Opportunity:
    return svc.create(actor, body)


@router.get("/opportunities/{oid}", response_model=Opportunity)
def get_opportunity(oid: str, svc: ServiceDep, actor: TenantDep) -> Opportunity:
    return svc.get(actor, oid)


@router.get("/opportunities/{oid}/documents/{document_id}", response_model=Document)
def document(oid: str, document_id: str, svc: ServiceDep, actor: TenantDep) -> Document:
    obj = svc.get(actor, oid)
    for item in obj.documents:
        if item.id == document_id:
            return item
    raise DomainError("Document not found", 404)


@router.post("/opportunities/{oid}/uploads", status_code=403)
def upload(oid: str, svc: ServiceDep, actor: TenantDep) -> None:
    svc.get(actor, oid)
    raise DomainError("Uploads disabled. Select a server-controlled synthetic sample.", 403)


@router.get("/opportunities/{oid}/jobs/{jid}", response_model=Job)
def get_job(oid: str, jid: str, svc: ServiceDep, actor: TenantDep) -> Job:
    return svc.get_job(actor, oid, jid)


@router.post("/opportunities/{oid}/jobs/{jid}/cancel", response_model=Job)
def cancel_job(oid: str, jid: str, svc: ServiceDep, actor: TenantDep) -> Job:
    return svc.cancel_job(actor, oid, jid)


@router.patch("/opportunities/{oid}/clarifications/{qid}", response_model=Opportunity)
def edit_question(
    oid: str, qid: str, body: ReviewCommand, svc: ServiceDep, actor: TenantDep
) -> Opportunity:
    return svc.mutate(actor, oid, qid, body)


@router.post("/opportunities/{oid}/clarifications/{qid}/approve", response_model=Opportunity)
def approve_question(
    oid: str, qid: str, body: ApproveCommand, svc: ServiceDep, actor: TenantDep
) -> Opportunity:
    return svc.mutate(actor, oid, qid, body)


@router.post("/opportunities/{oid}/guidance/{candidate_id}/review", response_model=Opportunity)
def review_guidance(
    oid: str, candidate_id: str, body: GuidanceReviewCommand, svc: ServiceDep, actor: TenantDep
) -> Opportunity:
    return svc.review_guidance(actor, oid, candidate_id, body)


@router.post("/opportunities/{oid}/guidance/{finding_id}/refresh", response_model=Job, status_code=202)
def refresh_guidance(
    oid: str, finding_id: str, body: GuidanceRefreshCommand, svc: ServiceDep, actor: TenantDep
) -> Job:
    return svc.request_guidance_refresh(actor, oid, finding_id, body)


@router.post("/opportunities/{oid}/clarifications/{qid}/answers", response_model=Opportunity)
def answer(
    oid: str, qid: str, body: AnswerCommand, svc: ServiceDep, actor: TenantDep
) -> Opportunity:
    return svc.mutate(actor, oid, qid, body)


@router.get("/opportunities/{oid}/exports/preview", response_model=Preview)
def export_preview(oid: str, svc: ServiceDep, actor: TenantDep) -> Preview:
    return preview(svc.get(actor, oid))


@router.post("/opportunities/{oid}/issues", response_model=IssueInfo, status_code=201)
def issue(oid: str, body: IssueCommand, svc: ServiceDep, actor: TenantDep) -> IssueInfo:
    return svc.issue(actor, oid, body)


@router.get("/opportunities/{oid}/issues/{iid}/{audience}")
def download(
    oid: str, iid: str, audience: Literal["client", "internal"], svc: ServiceDep, actor: TenantDep
) -> Response:
    content, number = svc.download(actor, oid, iid, audience)
    prefix = "Client_Clarifications" if audience == "client" else "Internal_Review"
    return Response(
        content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{prefix}_{number:03d}.xlsx"'},
    )


@router.post("/opportunities/{oid}/sample-amendment", response_model=Opportunity)
def amendment(oid: str, body: RevisionCommand, svc: ServiceDep, actor: TenantDep) -> Opportunity:
    return svc.amend(actor, oid, body.expected_revision)
