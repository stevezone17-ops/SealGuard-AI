from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import select, update

from app.api.assets import get_asset
from app.api.auth import CurrentUser, database, mutation
from app.api.workspaces import grant
from app.core.schema import alert_events, alerts, audit, runs, snapshots, work_orders

router = APIRouter(prefix="/api/v1/workspaces/{workspace_id}", tags=["maintenance"])


class WorkOrder(BaseModel):
    asset_id: UUID
    title: Annotated[str, Field(min_length=1, max_length=240)]


class WorkStatus(BaseModel):
    status: Literal["in_progress", "closed", "canceled"]


def history(request, user, workspace_id, table, limit, asset_id=None):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        query = select(table).where(table.c.workspace_id == workspace_id)
        if asset_id is not None:
            get_asset(conn, workspace_id, asset_id)
            query = query.where(table.c.asset_id == asset_id)
        rows = conn.execute(query.order_by(table.c.created_at.desc(), table.c.id).limit(limit))
        return [dict(row) for row in rows.mappings()]


@router.get("/assets/{asset_id}/snapshots")
def twin_history(
    workspace_id: UUID,
    asset_id: UUID,
    request: Request,
    user: CurrentUser,
    limit: Annotated[int, Query(ge=1, le=100)] = 30,
):
    return {"snapshots": history(request, user, workspace_id, snapshots, limit, asset_id)}


@router.get("/runs")
def list_runs(workspace_id: UUID, request: Request, user: CurrentUser):
    return {"runs": history(request, user, workspace_id, runs, 100)}


@router.get("/alerts")
def list_alerts(workspace_id: UUID, request: Request, user: CurrentUser):
    return {"alerts": history(request, user, workspace_id, alerts, 100)}


@router.get("/alerts/{alert_id}/events")
def incident_events(workspace_id: UUID, alert_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        rows = conn.execute(
            select(alert_events)
            .where(alert_events.c.workspace_id == workspace_id, alert_events.c.alert_id == alert_id)
            .order_by(alert_events.c.created_at)
            .limit(100)
        )
        return {"events": [dict(row) for row in rows.mappings()]}


@router.post("/alerts/{alert_id}/acknowledge", dependencies=[Depends(mutation)])
def acknowledge(workspace_id: UUID, alert_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "operate")
        stmt = alerts.c.workspace_id == workspace_id, alerts.c.id == alert_id
        state = conn.scalar(select(alerts.c.state).where(*stmt).with_for_update())
        if state is None:
            raise HTTPException(404)
        existing = conn.scalar(
            select(alert_events.c.id)
            .where(
                alert_events.c.workspace_id == workspace_id,
                alert_events.c.alert_id == alert_id,
                alert_events.c.action == "acknowledged",
            )
            .limit(1)
        )
        if existing is None:
            if state == "open":
                conn.execute(update(alerts).where(*stmt).values(state="acknowledged"))
            conn.execute(
                alert_events.insert().values(
                    workspace_id=workspace_id,
                    alert_id=alert_id,
                    action="acknowledged",
                    details={"actor": str(user["id"])},
                )
            )
    return {"acknowledged": True}


@router.get("/work-orders")
def list_orders(workspace_id: UUID, request: Request, user: CurrentUser):
    return {"orders": history(request, user, workspace_id, work_orders, 100)}


@router.post("/work-orders", status_code=201, dependencies=[Depends(mutation)])
def create_order(workspace_id: UUID, request: Request, user: CurrentUser, payload: WorkOrder):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "configure")
        get_asset(conn, workspace_id, payload.asset_id)
        order = (
            conn.execute(
                work_orders.insert()
                .values(workspace_id=workspace_id, status="open", **payload.model_dump())
                .returning(work_orders)
            )
            .mappings()
            .one()
        )
        conn.execute(
            audit.insert().values(
                workspace_id=workspace_id,
                actor_id=user["id"],
                action="work_order_created",
                details={"order": str(order["id"])},
            )
        )
    return dict(order)


@router.patch("/work-orders/{order_id}", dependencies=[Depends(mutation)])
def transition(
    workspace_id: UUID, order_id: UUID, request: Request, user: CurrentUser, payload: WorkStatus
):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "configure")
        stmt = work_orders.c.workspace_id == workspace_id, work_orders.c.id == order_id
        current = conn.scalar(select(work_orders.c.status).where(*stmt).with_for_update())
        if current is None:
            raise HTTPException(404)
        transitions = {"open": {"in_progress", "canceled"}, "in_progress": {"closed", "canceled"}}
        if payload.status not in transitions.get(current, set()):
            raise HTTPException(409)
        conn.execute(update(work_orders).where(*stmt).values(status=payload.status))
        conn.execute(
            audit.insert().values(
                workspace_id=workspace_id,
                actor_id=user["id"],
                action="work_order_transition",
                details={"order": str(order_id), "status": payload.status},
            )
        )
    return {"id": order_id, "status": payload.status}
