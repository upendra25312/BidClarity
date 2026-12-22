from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from bidclarity.api.routes.resources import router
from bidclarity.application.service import Service
from bidclarity.core.errors import DomainError
from bidclarity.core.settings import Settings
from bidclarity.persistence.database import Database


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(
        title="BidClarity", version="0.1.0", description="Synthetic fixture API. No live AI."
    )
    app.state.service = Service(Database(settings.db_url()), settings)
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
        # Bounded body before parsing; uploads are disabled regardless of MIME type.
        if request.method in {"POST", "PATCH", "PUT"}:
            data = bytearray()
            async for chunk in request.stream():
                data.extend(chunk)
                if len(data) > 65536:
                    return JSONResponse(
                        {"detail": "Request exceeds fixture size limit"}, status_code=413
                    )
            request._body = bytes(data)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    return app


app = create_app()
