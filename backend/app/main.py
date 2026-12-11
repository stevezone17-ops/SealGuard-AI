import json
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from starlette.middleware.cors import CORSMiddleware

from app.api.system import router
from app.core.config import Settings
from app.schemas.system import ErrorResponse
from app.services.system import API_VERSION

logger = logging.getLogger("uvicorn.error")


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved = settings if settings is not None else Settings()
    app = FastAPI(title="SealGuard AI API", version=API_VERSION)
    app.state.settings = resolved
    app.include_router(router)
    app.add_middleware(CORSMiddleware, allow_origins=resolved.cors_origins, allow_methods=["GET"])

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        logger.info(json.dumps({"event": "http_error", "status": exc.status_code}))
        error = ErrorResponse(
            code=f"http_{exc.status_code}", message="The request could not be completed."
        )
        return JSONResponse(
            status_code=exc.status_code, content=error.model_dump(), headers=exc.headers
        )

    return app


app = create_app()
