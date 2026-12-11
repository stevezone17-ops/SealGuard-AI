from fastapi import APIRouter, Request, Response

from app.schemas.datasets import DatasetStatus
from app.services.datasets import describe_datasets

router = APIRouter(prefix="/api/v1/datasets", tags=["datasets"])


@router.get("/status")
def status(request: Request, response: Response) -> list[DatasetStatus]:
    response.headers["Cache-Control"] = "no-store"
    return describe_datasets(request.app.state.settings.data_root)
