from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert

from app.api.auth import CurrentUser, database, mutation
from app.api.workspaces import grant
from app.core.schema import (
    alerts,
    assets,
    components,
    inspections,
    predictions,
    sensors,
    snapshots,
    telemetry,
    visual,
    work_orders,
)
from app.schemas.telemetry import SENSORS

router = APIRouter(prefix="/api/v1/workspaces/{workspace_id}/assets", tags=["assets"])
PageSize = Annotated[int, Query(ge=1, le=200)]


class AssetName(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=128)]


class AssetCreate(AssetName):
    external_id: Annotated[str, Field(pattern=r"^hydraulic-[0-9]{3}$")]


class SensorCreate(BaseModel):
    code: str


def asset_condition(workspace_id, asset_id):
    return (assets.c.workspace_id == workspace_id, assets.c.id == asset_id)


def get_asset(connection, workspace_id, asset_id):
    row = connection.execute(select(assets).where(*asset_condition(workspace_id, asset_id)))
    item = row.mappings().one_or_none()
    if item is None:
        raise HTTPException(404)
    return dict(item)


@router.get("")
def list_assets(
    workspace_id: UUID,
    request: Request,
    user: CurrentUser,
    limit: PageSize = 50,
    after: UUID | None = None,
):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        stmt = select(assets).where(assets.c.workspace_id == workspace_id)
        if after is not None:
            stmt = stmt.where(assets.c.id > after)
        records = conn.execute(stmt.order_by(assets.c.id).limit(limit + 1)).mappings().all()
    return {
        "assets": [dict(row) for row in records[:limit]],
        "after": records[limit - 1]["id"] if len(records) > limit else None,
    }


@router.post("", status_code=201, dependencies=[Depends(mutation)])
def create_asset(workspace_id: UUID, request: Request, user: CurrentUser, payload: AssetCreate):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "configure")
        row = (
            conn.execute(
                insert(assets)
                .values(workspace_id=workspace_id, **payload.model_dump())
                .on_conflict_do_nothing(constraint="uq_assets_workspace_code")
                .returning(assets)
            )
            .mappings()
            .one_or_none()
        )
        if row is None:
            raise HTTPException(409)
    return dict(row)


@router.get("/{asset_id}")
def detail(workspace_id: UUID, asset_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        return get_asset(conn, workspace_id, asset_id)


@router.get("/{asset_id}/overview")
def asset_overview(workspace_id: UUID, asset_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        result = {"asset": get_asset(conn, workspace_id, asset_id)}
        for key, table in (
            ("components", components),
            ("sensors", sensors),
            ("snapshots", snapshots),
            ("alerts", alerts),
            ("orders", work_orders),
        ):
            rows = conn.execute(
                select(table)
                .where(table.c.workspace_id == workspace_id, table.c.asset_id == asset_id)
                .order_by(table.c.created_at.desc(), table.c.id)
                .limit(50)
            ).mappings()
            result[key] = [dict(row) for row in rows]
        latest = (
            select(telemetry)
            .where(telemetry.c.workspace_id == workspace_id, telemetry.c.asset_id == asset_id)
            .distinct(telemetry.c.sensor_id)
            .order_by(telemetry.c.sensor_id, telemetry.c.event_time.desc(), telemetry.c.id.desc())
        )
        result["readings"] = [dict(row) for row in conn.execute(latest).mappings()]
        for key, table in (("predictions", predictions), ("inspections", visual)):
            query = (
                select(table)
                .join(
                    inspections,
                    (
                        (table.c.workspace_id == inspections.c.workspace_id)
                        & (table.c.inspection_id == inspections.c.id)
                    ),
                )
                .where(table.c.workspace_id == workspace_id, inspections.c.asset_id == asset_id)
                .order_by(table.c.created_at.desc())
                .limit(50)
            )
            result[key] = [dict(row) for row in conn.execute(query).mappings()]
        return {**result, "history_limit": 50}


@router.patch("/{asset_id}", dependencies=[Depends(mutation)])
def patch_asset(
    workspace_id: UUID, asset_id: UUID, request: Request, user: CurrentUser, payload: AssetName
):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "configure")
        conn.execute(
            update(assets).where(*asset_condition(workspace_id, asset_id)).values(name=payload.name)
        )
        return get_asset(conn, workspace_id, asset_id)


@router.get("/{asset_id}/sensors")
def list_sensors(workspace_id: UUID, asset_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        get_asset(conn, workspace_id, asset_id)
        rows = conn.execute(
            select(sensors)
            .where(sensors.c.workspace_id == workspace_id, sensors.c.asset_id == asset_id)
            .order_by(sensors.c.code)
        ).mappings()
        return {"sensors": [dict(row) for row in rows]}


@router.post("/{asset_id}/sensors", status_code=201, dependencies=[Depends(mutation)])
def create_sensor(
    workspace_id: UUID, asset_id: UUID, request: Request, user: CurrentUser, payload: SensorCreate
):
    if payload.code not in SENSORS:
        raise HTTPException(422)
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "configure")
        get_asset(conn, workspace_id, asset_id)
        row = (
            conn.execute(
                insert(sensors)
                .values(
                    workspace_id=workspace_id,
                    asset_id=asset_id,
                    code=payload.code,
                    unit=SENSORS[payload.code][1],
                )
                .on_conflict_do_nothing(constraint="uq_sensor_asset_code")
                .returning(sensors)
            )
            .mappings()
            .one_or_none()
        )
        if row is None:
            raise HTTPException(409)
    return dict(row)


@router.get("/{asset_id}/telemetry")
def samples(
    workspace_id: UUID,
    asset_id: UUID,
    request: Request,
    user: CurrentUser,
    sensor_id: UUID,
    limit: PageSize = 100,
    before: datetime | None = None,
    after: datetime | None = None,
):
    if any(value is not None and value.tzinfo is None for value in (before, after)):
        raise HTTPException(422)
    if after is not None and after >= (before or datetime.now(UTC)):
        raise HTTPException(422)
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        get_asset(conn, workspace_id, asset_id)
        rows = (
            conn.execute(
                select(telemetry)
                .where(
                    telemetry.c.workspace_id == workspace_id,
                    telemetry.c.asset_id == asset_id,
                    telemetry.c.sensor_id == sensor_id,
                    telemetry.c.event_time < (before or datetime.now(UTC)),
                    *([telemetry.c.event_time >= after] if after is not None else []),
                )
                .order_by(telemetry.c.event_time.desc(), telemetry.c.id.desc())
                .limit(limit)
            )
            .mappings()
            .all()
        )
    return {"events": [dict(row) for row in rows]}


@router.get("/{asset_id}/statistics")
def statistics(
    workspace_id: UUID,
    asset_id: UUID,
    sensor_id: UUID,
    request: Request,
    user: CurrentUser,
    limit: PageSize = 200,
):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        get_asset(conn, workspace_id, asset_id)
        window = (
            select(telemetry.c.value)
            .where(
                telemetry.c.workspace_id == workspace_id,
                telemetry.c.asset_id == asset_id,
                telemetry.c.sensor_id == sensor_id,
            )
            .order_by(telemetry.c.event_time.desc())
            .limit(limit)
            .subquery()
        )
        result = (
            conn.execute(
                select(
                    func.count().label("samples"),
                    func.avg(window.c.value).label("mean"),
                    func.min(window.c.value).label("min"),
                    func.max(window.c.value).label("max"),
                )
            )
            .mappings()
            .one()
        )
    return dict(result)
