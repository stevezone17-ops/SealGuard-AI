from datetime import UTC, datetime, timedelta
from time import perf_counter
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Query, Request
from sqlalchemy import func, select

from app.api.auth import CurrentUser, database
from app.api.workspaces import grant
from app.core.schema import (
    alerts,
    assets,
    jobs,
    predictions,
    sensors,
    snapshots,
    telemetry,
    visual,
    work_orders,
)

router = APIRouter(prefix="/api/v1/workspaces/{workspace_id}/fleet", tags=["fleet"])


def recorded_assets(workspace_id):
    state = (
        select(snapshots.c.snapshot["state"].astext)
        .where(snapshots.c.workspace_id == workspace_id, snapshots.c.asset_id == assets.c.id)
        .order_by(snapshots.c.created_at.desc(), snapshots.c.id.desc())
        .limit(1)
        .scalar_subquery()
    )
    return (
        select(assets, func.coalesce(state, "insufficient_data").label("condition"))
        .where(assets.c.workspace_id == workspace_id)
        .subquery()
    )


@router.get("")
def fleet_page(
    workspace_id: UUID,
    request: Request,
    user: CurrentUser,
    page: Annotated[int, Query(ge=1, le=100000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    q: Annotated[str, Query(max_length=128)] = "",
    condition: Annotated[str, Query(max_length=40)] = "",
    sort: Literal["name", "external_id", "created_at", "id"] = "name",
    direction: Literal["asc", "desc"] = "asc",
):
    started = perf_counter()
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        rows = recorded_assets(workspace_id)
        predicates = []
        if q:
            # Escape SQL wildcards: search is literal substring matching.
            term = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            predicates.append(
                (rows.c.name.ilike("%" + term + "%", escape="\\"))
                | (rows.c.external_id.ilike("%" + term + "%", escape="\\"))
            )
        if condition:
            predicates.append(rows.c.condition == condition)
        total = conn.scalar(select(func.count()).select_from(rows).where(*predicates))
        order = getattr(rows.c[sort], direction)()
        records = (
            conn.execute(
                select(rows)
                .where(*predicates)
                .order_by(order, rows.c.id)
                .offset((page - 1) * page_size)
                .limit(page_size)
            )
            .mappings()
            .all()
        )
    return {
        "assets": [dict(row) for row in records],
        "total": total,
        "page": page,
        "page_size": page_size,
        "query_ms": (perf_counter() - started) * 1000,
    }


@router.get("/summary")
def fleet_summary(
    workspace_id: UUID,
    request: Request,
    user: CurrentUser,
    silence_seconds: Annotated[int, Query(ge=1, le=86400)] = 60,
):
    started = perf_counter()
    observed_at = datetime.now(UTC)
    cutoff = observed_at - timedelta(seconds=silence_seconds)
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        recorded = recorded_assets(workspace_id)
        conditions = dict(
            conn.execute(
                select(recorded.c.condition, func.count()).group_by(recorded.c.condition)
            ).all()
        )
        alert_counts = dict(
            conn.execute(
                select(alerts.c.state, func.count())
                .where(alerts.c.workspace_id == workspace_id)
                .group_by(alerts.c.state)
            ).all()
        )
        maintenance = dict(
            conn.execute(
                select(work_orders.c.status, func.count())
                .where(work_orders.c.workspace_id == workspace_id)
                .group_by(work_orders.c.status)
            ).all()
        )
        latest = (
            select(telemetry.c.sensor_id, func.max(telemetry.c.event_time).label("last_time"))
            .where(telemetry.c.workspace_id == workspace_id)
            .group_by(telemetry.c.sensor_id)
            .subquery()
        )
        freshness = (
            conn.execute(
                select(
                    func.count().label("configured"),
                    func.count().filter(latest.c.last_time >= cutoff).label("recent"),
                    func.count().filter(latest.c.last_time < cutoff).label("delayed"),
                    func.count().filter(latest.c.last_time.is_(None)).label("never_seen"),
                )
                .select_from(sensors.outerjoin(latest, sensors.c.id == latest.c.sensor_id))
                .where(sensors.c.workspace_id == workspace_id)
            )
            .mappings()
            .one()
        )
        inference = {
            key: conn.scalar(
                select(func.count()).select_from(table).where(table.c.workspace_id == workspace_id)
            )
            for key, table in (("predictions", predictions), ("inspections", visual))
        }
        inference["jobs"] = conn.scalar(
            select(func.count())
            .select_from(jobs)
            .where(jobs.c.workspace_id == workspace_id, jobs.c.actor_id == user["id"])
        )
    return {
        "assets": sum(conditions.values()),
        "conditions": conditions,
        "alerts": alert_counts,
        "maintenance": maintenance,
        "sensors": dict(freshness),
        **inference,
        "observed_at": observed_at,
        "silence_seconds": silence_seconds,
        "freshness_definition": (
            "Last stored event timestamp per configured sensor; "
            "not equipment connectivity or measurement validity."
        ),
        "query_ms": (perf_counter() - started) * 1000,
    }
