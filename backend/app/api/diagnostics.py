from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select

from app.api.assets import get_asset
from app.api.auth import CurrentUser, database, mutation
from app.api.workspaces import grant
from app.core.schema import diagnostics, sensor_thresholds, sensors, telemetry
from app.services.diagnostics import diagnose

router = APIRouter(
    prefix="/api/v1/workspaces/{workspace_id}/assets/{asset_id}/diagnostics",
    tags=["diagnostic evidence"],
)


@router.get("")
def history(workspace_id: UUID, asset_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        get_asset(conn, workspace_id, asset_id)
        rows = (
            conn.execute(
                select(diagnostics)
                .where(
                    diagnostics.c.workspace_id == workspace_id, diagnostics.c.asset_id == asset_id
                )
                .order_by(diagnostics.c.created_at.desc())
                .limit(100)
            )
            .mappings()
            .all()
        )
        return {"items": [dict(row) for row in rows]}


@router.post("", dependencies=[Depends(mutation)])
def generate(workspace_id: UUID, asset_id: UUID, request: Request, user: CurrentUser):
    now = datetime.now(UTC)
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "inspect")
        get_asset(conn, workspace_id, asset_id)
        rows = (
            conn.execute(
                select(telemetry, sensors.c.code)
                .join(
                    sensors,
                    (sensors.c.id == telemetry.c.sensor_id)
                    & (sensors.c.workspace_id == telemetry.c.workspace_id),
                )
                .where(
                    telemetry.c.workspace_id == workspace_id,
                    telemetry.c.asset_id == asset_id,
                    telemetry.c.event_time >= now - timedelta(seconds=300),
                )
                .order_by(telemetry.c.event_time.desc(), telemetry.c.id)
                .limit(1000)
            )
            .mappings()
            .all()
        )
        thresholds = (
            conn.execute(
                select(sensor_thresholds, sensors.c.code)
                .join(
                    sensors,
                    (sensors.c.id == sensor_thresholds.c.sensor_id)
                    & (sensors.c.workspace_id == sensor_thresholds.c.workspace_id),
                )
                .where(
                    sensor_thresholds.c.workspace_id == workspace_id,
                    sensor_thresholds.c.asset_id == asset_id,
                )
                .order_by(sensor_thresholds.c.created_at.desc(), sensor_thresholds.c.id)
                .limit(1000)
            )
            .mappings()
            .all()
        )
        bounds = {}
        for row in thresholds:
            if row["code"] not in bounds:
                bounds[row["code"]] = (row["lower_bound"], row["upper_bound"])
        result = diagnose(list(rows), now, bounds)
        identifier = conn.scalar(
            diagnostics.insert()
            .values(workspace_id=workspace_id, asset_id=asset_id, result=result)
            .returning(diagnostics.c.id)
        )
        return {"id": identifier, "result": result}
