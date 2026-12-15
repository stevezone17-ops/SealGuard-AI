from fastapi import APIRouter, Request, Response

router = APIRouter(tags=["system"])


@router.get("/ready")
def readiness(request: Request, response: Response) -> dict:
    database = request.app.state.database
    if database is None:
        return {"ready": True, "mode": "sqlite_research"}
    ready = database.ready()
    if not ready:
        response.status_code = 503
    return {"ready": ready, "mode": "postgresql"}
