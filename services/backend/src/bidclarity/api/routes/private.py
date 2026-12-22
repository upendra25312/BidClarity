"""Private routes are mounted only in explicitly approved local_private mode."""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, Request, Response

from bidclarity.application.private_vault import PrivateVault
from bidclarity.core.errors import DomainError
from bidclarity.schemas.models import (
    PrivateDocumentDetail,
    PrivateDocumentInfo,
    PrivateHealth,
    PrivateLoginCommand,
    PrivateMemberAdd,
    PrivateProject,
    PrivateProjectCreate,
    PrivateSessionInfo,
)

router = APIRouter(prefix="/api/v1/private")


def vault(request: Request) -> PrivateVault:
    return request.app.state.vault


VaultDep = Annotated[PrivateVault, Depends(vault)]


def actor(svc: VaultDep, authorization: Annotated[str | None, Header()] = None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise DomainError("Private login required", 401)
    return svc.authenticate(authorization[7:])


ActorDep = Annotated[str, Depends(actor)]


@router.get("/health", response_model=PrivateHealth)
def health() -> PrivateHealth:
    return PrivateHealth()


@router.post("/login", response_model=PrivateSessionInfo)
def login(body: PrivateLoginCommand, svc: VaultDep) -> PrivateSessionInfo:
    token, expiry = svc.login(body.username, body.password)
    return PrivateSessionInfo(token=token, expires_at=expiry)


@router.post("/logout", status_code=204)
def logout(svc: VaultDep, authorization: Annotated[str | None, Header()] = None) -> Response:
    if authorization and authorization.startswith("Bearer "):
        svc.logout(authorization[7:])
    return Response(status_code=204)


@router.get("/projects", response_model=list[PrivateProject])
def projects(svc: VaultDep, user: ActorDep) -> list[PrivateProject]:
    return [PrivateProject.model_validate(item) for item in svc.list_projects(user)]


@router.post("/projects", response_model=PrivateProject, status_code=201)
def create_project(body: PrivateProjectCreate, svc: VaultDep, user: ActorDep) -> PrivateProject:
    return PrivateProject.model_validate(svc.create_project(user, body.name))


@router.post("/projects/{project_id}/members", status_code=204)
def add_member(project_id: str, body: PrivateMemberAdd, svc: VaultDep, user: ActorDep) -> Response:
    svc.add_member(user, project_id, body.username)
    return Response(status_code=204)


@router.get("/projects/{project_id}/documents", response_model=list[PrivateDocumentInfo])
def documents(project_id: str, svc: VaultDep, user: ActorDep) -> list[PrivateDocumentInfo]:
    return [PrivateDocumentInfo.model_validate(item) for item in svc.list_documents(user, project_id)]


@router.post("/projects/{project_id}/documents", response_model=PrivateDocumentInfo, status_code=201)
async def upload_document(
    project_id: str,
    request: Request,
    svc: VaultDep,
    user: ActorDep,
    x_document_name: Annotated[str | None, Header()] = None,
) -> PrivateDocumentInfo:
    if not x_document_name:
        raise DomainError("X-Document-Name header required", 422)
    if request.headers.get("content-type") != "application/octet-stream":
        raise DomainError("Use application/octet-stream for document uploads", 415)
    return PrivateDocumentInfo.model_validate(svc.upload(user, project_id, x_document_name, await request.body()))


@router.get("/projects/{project_id}/documents/{document_id}", response_model=PrivateDocumentDetail)
def get_document(project_id: str, document_id: str, svc: VaultDep, user: ActorDep) -> PrivateDocumentDetail:
    result = svc.get_document(user, project_id, document_id)
    assert isinstance(result, dict)
    return PrivateDocumentDetail.model_validate(result)


@router.get("/projects/{project_id}/documents/{document_id}/original")
def original(project_id: str, document_id: str, svc: VaultDep, user: ActorDep) -> Response:
    detail = svc.get_document(user, project_id, document_id)
    assert isinstance(detail, dict)
    result = svc.get_document(user, project_id, document_id, original=True)
    assert isinstance(result, bytes)
    return Response(result, media_type="application/octet-stream", headers={"Content-Disposition": f'attachment; filename="{detail["name"]}"'})


@router.delete("/projects/{project_id}/documents/{document_id}", status_code=204)
def delete_document(project_id: str, document_id: str, svc: VaultDep, user: ActorDep) -> Response:
    svc.delete_document(user, project_id, document_id)
    return Response(status_code=204)


@router.delete("/projects/{project_id}", status_code=204)
def delete_project(project_id: str, svc: VaultDep, user: ActorDep) -> Response:
    svc.delete_project(user, project_id)
    return Response(status_code=204)
