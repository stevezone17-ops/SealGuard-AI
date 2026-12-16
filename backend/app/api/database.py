from functools import lru_cache
from pathlib import Path

from alembic.script import ScriptDirectory
from fastapi import APIRouter, Request, Response

router = APIRouter(tags=["system"])


@lru_cache(maxsize=1)
def expected_revision():
    return ScriptDirectory(
        str(Path(__file__).resolve().parents[2] / "migrations")
    ).get_current_head()


@router.get("/ready")
@router.get("/health/ready")
def readiness(request: Request, response: Response) -> dict:
    database = request.app.state.database
    if database is None:
        return {"ready": True, "mode": "sqlite_research"}
    ready = database.ready(expected_revision())
    if not ready:
        response.status_code = 503
    return {"ready": ready, "mode": "postgresql"}


@router.get("/health/live")
def live():
    return {"status": "alive"}
