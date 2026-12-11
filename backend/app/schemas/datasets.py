from typing import Annotated, Literal

from pydantic import BaseModel, Field


class ManifestStatus(BaseModel):
    acquisition: Literal["unavailable", "acquired"] = "unavailable"
    validation: Literal["pending", "passed", "failed"] = "pending"
    processing: Literal["pending", "complete"] = "pending"
    records: Annotated[int, Field(strict=True, ge=0)] | None = None


class DatasetStatus(ManifestStatus):
    id: str
    version: str
    readiness: Literal["unavailable", "pending", "ready", "failed"]
    limitation: str
