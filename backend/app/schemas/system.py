from typing import Literal

from pydantic import BaseModel


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Module(BaseModel):
    id: str
    name: str
    state: Literal["implemented", "planned"]


class SystemStatus(BaseModel):
    api_version: str
    environment: str
    modules: list[Module]


class ErrorResponse(BaseModel):
    code: str
    message: str
