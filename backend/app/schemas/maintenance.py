from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator

Priority = Literal["low", "normal", "high", "urgent"]


class WorkFields(BaseModel):
    assignee_id: UUID | None = None
    priority: Priority = "normal"
    scheduled_at: datetime | None = None
    due_at: datetime | None = None
    notes: Annotated[str, Field(max_length=4000)] = ""
    completion_information: Annotated[str, Field(max_length=4000)] = ""

    @field_validator("scheduled_at", "due_at")
    @classmethod
    def aware(cls, value):
        if value is not None and value.tzinfo is None:
            raise ValueError("Timezone-aware timestamps required")
        return value

    @model_validator(mode="after")
    def dates(self):
        if self.scheduled_at and self.due_at and self.scheduled_at > self.due_at:
            raise ValueError("Due date precedes schedule")
        return self


class WorkOrder(WorkFields):
    asset_id: UUID
    title: Annotated[str, Field(min_length=1, max_length=240)]


class WorkUpdate(WorkFields):
    status: Literal["in_progress", "closed", "canceled"] | None = None
    title: Annotated[str | None, Field(min_length=1, max_length=240)] = None
