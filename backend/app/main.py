import hmac
import json
import logging
from collections.abc import Awaitable, Callable
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from starlette.exceptions import HTTPException
from starlette.middleware.cors import CORSMiddleware

from app.api.assets import router as assets_router
from app.api.auth import LoginBudget
from app.api.auth import router as auth_router
from app.api.database import router as database_router
from app.api.datasets import router as datasets_router
from app.api.diagnostics import router as diagnostics_router
from app.api.explanations import router as explanations_router
from app.api.fleet import router as fleet_router
from app.api.history import router as history_router
from app.api.iot import install_iot, iot_runtime
from app.api.jobs import router as jobs_router
from app.api.maintenance import router as maintenance_router
from app.api.predictions import router as predictions_router
from app.api.recommendations import router as recommendations_router
from app.api.system import router
from app.api.thresholds import router as thresholds_router
from app.api.vision import router as vision_router
from app.api.workspaces import router as workspaces_router
from app.core.config import Settings
from app.core.database import Database
from app.core.metrics import RequestMetrics
from app.schemas.system import ErrorResponse
from app.services.system import API_VERSION

logger = logging.getLogger("uvicorn.error")


def error_response(request: Request, status: int, code: str, message: str) -> JSONResponse:
    request_id: str = request.state.request_id
    logger.log(
        logging.ERROR if status >= 500 else logging.INFO,
        json.dumps({"event": code, "status": status, "request_id": request_id}),
    )
    error = ErrorResponse(code=code, message=message, request_id=request_id)
    return JSONResponse(status_code=status, content=error.model_dump())


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved = settings if settings is not None else Settings()
    app = FastAPI(title="SealGuard AI API", version=API_VERSION, lifespan=iot_runtime)
    app.state.settings = resolved
    app.state.request_metrics = RequestMetrics()

    @app.get("/metrics", include_in_schema=False)
    def metrics(request: Request):
        if resolved.metrics_token is None:
            raise HTTPException(404)
        expected = "Bearer " + resolved.metrics_token.get_secret_value()
        supplied = request.headers.get("authorization", "")
        if not hmac.compare_digest(expected.encode(), supplied.encode()):
            raise HTTPException(401)
        return PlainTextResponse(
            app.state.request_metrics.render(), media_type="text/plain; version=0.0.4"
        )

    app.state.database = (
        Database(resolved.database_url.get_secret_value()) if resolved.database_url else None
    )
    app.include_router(database_router)
    app.state.login_budget = LoginBudget()
    app.include_router(auth_router)
    app.include_router(workspaces_router)
    app.include_router(assets_router)
    app.include_router(fleet_router)
    app.include_router(explanations_router)
    app.include_router(diagnostics_router)
    app.include_router(recommendations_router)
    app.include_router(thresholds_router)
    app.include_router(maintenance_router)
    app.include_router(history_router)
    app.include_router(jobs_router)
    app.include_router(router)
    app.include_router(datasets_router)
    app.include_router(predictions_router)
    app.include_router(vision_router)
    install_iot(app)

    @app.middleware("http")
    async def identify_request(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request.state.request_id = uuid4().hex
        started = perf_counter()
        try:
            response = await call_next(request)
        except Exception as exc:
            logger.error(
                json.dumps(
                    {
                        "event": "unhandled_exception",
                        "type": type(exc).__name__,
                        "request_id": request.state.request_id,
                    }
                )
            )
            response = error_response(
                request, 500, "internal_error", "The service could not complete the request."
            )
        response.headers["X-Request-ID"] = request.state.request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.url.path.startswith("/api/") or request.url.path == "/metrics":
            response.headers["Cache-Control"] = "no-store"
        app.state.request_metrics.observe(response.status_code, perf_counter() - started)
        if resolved.database_url:
            logger.info(
                json.dumps(
                    {
                        "event": "request",
                        "request_id": request.state.request_id,
                        "method": request.method,
                        "status": response.status_code,
                        "elapsed_ms": round((perf_counter() - started) * 1000, 3),
                    }
                )
            )
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        response = error_response(
            request,
            exc.status_code,
            f"http_{exc.status_code}",
            "The request could not be completed.",
        )
        if exc.headers:
            response.headers.update(exc.headers)
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        return error_response(request, 422, "invalid_request", "Request validation failed.")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved.cors_origins,
        allow_methods=["GET"],
        expose_headers=["X-Request-ID"],
    )
    return app


app = create_app()
