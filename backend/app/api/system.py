from fastapi import APIRouter, Request

from app.schemas.system import Health, SystemStatus
from app.services.system import describe_system

router = APIRouter(tags=["system"])


@router.get("/health")
async def health() -> Health:
    return Health()


@router.get("/api/v1/status")
async def status(request: Request) -> SystemStatus:
    return describe_system(request.app.state.settings)
