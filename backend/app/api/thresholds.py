from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select

from app.api.assets import get_asset
from app.api.auth import CurrentUser, database, mutation
from app.api.workspaces import grant
from app.core.schema import audit, sensor_thresholds, sensors

router = APIRouter(
    prefix="/api/v1/workspaces/{workspace_id}/assets/{asset_id}/sensors/{sensor_id}/thresholds",
    tags=["recorded sensor thresholds"],
)


class Threshold(BaseModel):
    lower_bound: Annotated[float | None, Field(allow_inf_nan=False)] = None
    upper_bound: Annotated[float | None, Field(allow_inf_nan=False)] = None
    source_note: Annotated[str, Field(min_length=1, max_length=240)]

    @model_validator(mode="after")
    def ordered(self):
        if (
            self.lower_bound is not None
            and self.upper_bound is not None
            and self.lower_bound >= self.upper_bound
        ):
            raise ValueError("Lower bound must be below upper bound")
        return self


def get_sensor(conn, workspace_id, asset_id, sensor_id):
    get_asset(conn, workspace_id, asset_id)
    row = (
        conn.execute(
            select(sensors).where(
                sensors.c.workspace_id == workspace_id,
                sensors.c.asset_id == asset_id,
                sensors.c.id == sensor_id,
            )
        )
        .mappings()
        .one_or_none()
    )
    if row is None:
        raise HTTPException(404)
    return row


@router.get("")
def list_thresholds(
    workspace_id: UUID, asset_id: UUID, sensor_id: UUID, request: Request, user: CurrentUser
):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        get_sensor(conn, workspace_id, asset_id, sensor_id)
        rows = conn.execute(
            select(sensor_thresholds)
            .where(
                sensor_thresholds.c.workspace_id == workspace_id,
                sensor_thresholds.c.asset_id == asset_id,
                sensor_thresholds.c.sensor_id == sensor_id,
            )
            .order_by(sensor_thresholds.c.created_at.desc(), sensor_thresholds.c.id.desc())
            .limit(100)
        ).mappings()
        return {
            "thresholds": [dict(row) for row in rows],
            "limit": 100,
            "purpose": (
                "Versioned operational chart references; "
                "frozen research alert rules remain separate."
            ),
        }


@router.post("", status_code=201, dependencies=[Depends(mutation)])
def record_threshold(
    workspace_id: UUID,
    asset_id: UUID,
    sensor_id: UUID,
    request: Request,
    user: CurrentUser,
    payload: Threshold,
):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "configure")
        sensor = get_sensor(conn, workspace_id, asset_id, sensor_id)
        row = (
            conn.execute(
                sensor_thresholds.insert()
                .values(
                    workspace_id=workspace_id,
                    asset_id=asset_id,
                    sensor_id=sensor_id,
                    unit=sensor["unit"],
                    actor_id=user["id"],
                    **payload.model_dump(),
                )
                .returning(sensor_thresholds)
            )
            .mappings()
            .one()
        )
        conn.execute(
            audit.insert().values(
                workspace_id=workspace_id,
                actor_id=user["id"],
                action="sensor_threshold_recorded",
                details={"threshold_id": str(row["id"]), "sensor_id": str(sensor_id)},
            )
        )
    return dict(row)
