from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from bidclarity.api.routes.private import router as private_router
from bidclarity.api.routes.resources import router
from bidclarity.application.private_questions import PrivateQuestions
from bidclarity.application.private_vault import PrivateVault
from bidclarity.application.service import Service
from bidclarity.core.errors import DomainError
from bidclarity.core.settings import Settings
from bidclarity.persistence.database import Database


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(
        title="BidClarity", version="0.1.0", description="Local fixture or approved offline private intake. No live AI.",
        docs_url=None if settings.mode == "local_private" else "/docs",
        redoc_url=None if settings.mode == "local_private" else "/redoc",
        openapi_url=None if settings.mode == "local_private" else "/openapi.json",
    )
    db = Database(settings.db_url())
    if settings.mode == "local_private":
        app.state.vault = PrivateVault(db, settings)
        app.state.private_questions = PrivateQuestions(app.state.vault)
        app.include_router(private_router)
    else:
        app.state.service = Service(db, settings)
        app.include_router(router)

    @app.exception_handler(DomainError)
    async def domain_error(_request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse({"detail": exc.message}, status_code=exc.status)

    @app.exception_handler(IntegrityError)
    async def conflict(_request: Request, _exc: IntegrityError) -> JSONResponse:
        return JSONResponse(
            {"detail": "Concurrent update conflict; reload before retrying"}, status_code=409
        )

    @app.middleware("http")
    async def boundary(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if settings.mode == "local_private":
            host = request.url.hostname
            if host != settings.private_hostname or (host not in {"localhost", "127.0.0.1"} and request.headers.get("x-forwarded-proto") != "https"):
                return JSONResponse({"detail": "Private HTTPS host required"}, status_code=403)
        # Bound request bodies before parsing. Private uploads are at most 8 MB.
        if request.method in {"POST", "PATCH", "PUT"}:
            data = bytearray()
            async for chunk in request.stream():
                data.extend(chunk)
                if len(data) > (8 * 1024 * 1024 if settings.mode == "local_private" else 65536):
                    return JSONResponse(
                        {"detail": "Request exceeds mode size limit"}, status_code=413
                    )
            request._body = bytes(data)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    return app


app = create_app()
