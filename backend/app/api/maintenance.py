from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import select, update

from app.api.assets import get_asset
from app.api.auth import CurrentUser, database, mutation
from app.api.workspaces import ROLE_GRANTS, grant
from app.core.schema import (
    alert_events,
    alerts,
    audit,
    memberships,
    runs,
    snapshots,
    users,
    work_order_activity,
    work_orders,
)
from app.schemas.maintenance import WorkOrder, WorkUpdate

router = APIRouter(prefix="/api/v1/workspaces/{workspace_id}", tags=["maintenance"])


def valid_assignee(conn, workspace_id, assignee_id):
    if (
        assignee_id is not None
        and conn.scalar(
            select(memberships.c.id)
            .join(users, users.c.id == memberships.c.user_id)
            .where(
                memberships.c.workspace_id == workspace_id,
                memberships.c.user_id == assignee_id,
                memberships.c.role.in_(["owner", "admin", "engineer", "operator"]),
                users.c.active.is_(True),
            )
        )
        is None
    ):
        raise HTTPException(422, "Assignee must be an active authorized workspace member")


@router.get("/maintenance-members")
def maintenance_members(workspace_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        rows = conn.execute(
            select(memberships.c.user_id, users.c.display_name, memberships.c.role)
            .join(users, users.c.id == memberships.c.user_id)
            .where(
                memberships.c.workspace_id == workspace_id,
                users.c.active.is_(True),
                memberships.c.role.in_(["owner", "admin", "engineer", "operator"]),
            )
            .order_by(memberships.c.user_id)
        ).mappings()
        return {"members": [dict(row) for row in rows]}


@router.get("/work-orders/{order_id}/activity")
def order_activity(workspace_id: UUID, order_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        if (
            conn.scalar(
                select(work_orders.c.id).where(
                    work_orders.c.workspace_id == workspace_id, work_orders.c.id == order_id
                )
            )
            is None
        ):
            raise HTTPException(404)
        rows = conn.execute(
            select(work_order_activity)
            .where(
                work_order_activity.c.workspace_id == workspace_id,
                work_order_activity.c.order_id == order_id,
            )
            .order_by(work_order_activity.c.created_at, work_order_activity.c.id)
            .limit(200)
        ).mappings()
        return {"events": [dict(row) for row in rows]}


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
        valid_assignee(conn, workspace_id, payload.assignee_id)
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
            work_order_activity.insert().values(
                workspace_id=workspace_id,
                order_id=order["id"],
                actor_id=user["id"],
                action="created",
                details=jsonable_encoder(payload.model_dump()),
            )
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
    workspace_id: UUID, order_id: UUID, request: Request, user: CurrentUser, payload: WorkUpdate
):
    with database(request).engine.begin() as conn:
        role = grant(conn, workspace_id, user["id"], "read")
        stmt = work_orders.c.workspace_id == workspace_id, work_orders.c.id == order_id
        current = (
            conn.execute(select(work_orders).where(*stmt).with_for_update())
            .mappings()
            .one_or_none()
        )
        if current is None:
            raise HTTPException(404)
        values = payload.model_dump(exclude_unset=True)
        if not values or any(
            values.get(key) is None for key in ("status", "title") if key in values
        ):
            raise HTTPException(422)
        if "configure" not in ROLE_GRANTS[role]:
            if (
                role != "operator"
                or current["assignee_id"] != user["id"]
                or set(values) - {"status", "notes", "completion_information"}
            ):
                raise HTTPException(403)
        transitions = {"open": {"in_progress", "canceled"}, "in_progress": {"closed", "canceled"}}
        if "status" in values and values["status"] not in transitions.get(current["status"], set()):
            raise HTTPException(409)
        if current["status"] in {"closed", "canceled"} and set(values) - {"notes"}:
            raise HTTPException(409)
        if "assignee_id" in values:
            valid_assignee(conn, workspace_id, values["assignee_id"])
        merged = {**dict(current), **values}
        if (
            merged["scheduled_at"]
            and merged["due_at"]
            and merged["scheduled_at"] > merged["due_at"]
        ):
            raise HTTPException(422, "Due date precedes schedule")
        if values.get("status") == "closed":
            values.update(completed_at=datetime.now(UTC), completed_by=user["id"])
        conn.execute(update(work_orders).where(*stmt).values(**values))
        conn.execute(
            work_order_activity.insert().values(
                workspace_id=workspace_id,
                order_id=order_id,
                actor_id=user["id"],
                action="updated",
                details=jsonable_encoder(values),
            )
        )
        conn.execute(
            audit.insert().values(
                workspace_id=workspace_id,
                actor_id=user["id"],
                action="work_order_updated",
                details={"order": str(order_id), "changes": jsonable_encoder(values)},
            )
        )
    return {"id": order_id, "status": values.get("status", current["status"])}


@router.get("/alerts/intelligence")
def intelligent_alerts(workspace_id: UUID, request: Request, user: CurrentUser):
    from app.services.priorities import prioritize

    return {
        "items": [
            {**row, "intelligence": prioritize(row)}
            for row in history(request, user, workspace_id, alerts, 100)
        ]
    }


class InvestigationUpdate(BaseModel):
    state: Literal["investigating", "resolved"]
    notes: str = Field(min_length=1, max_length=4000)
    investigator_id: UUID | None = None
    evidence_reference: str = Field(default="", max_length=240)


@router.post("/alerts/{alert_id}/investigation", dependencies=[Depends(mutation)])
def investigate(
    workspace_id: UUID,
    alert_id: UUID,
    request: Request,
    user: CurrentUser,
    payload: InvestigationUpdate,
):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "operate")
        current = (
            conn.execute(
                select(alerts)
                .where(alerts.c.workspace_id == workspace_id, alerts.c.id == alert_id)
                .with_for_update()
            )
            .mappings()
            .first()
        )
        if current is None:
            raise HTTPException(404)
        if current["state"] == "resolved":
            raise HTTPException(409, "Resolved incidents cannot be reopened")
        if payload.state == "resolved" and current["state"] != "investigating":
            raise HTTPException(409, "Investigate before manual resolution")
        if not payload.notes.strip():
            raise HTTPException(422, "Investigation or resolution notes are required")
        assignee = payload.investigator_id or user["id"]
        valid_assignee(conn, workspace_id, assignee)
        now = datetime.now(UTC)
        values = {"state": payload.state, "investigator_id": assignee}
        values["investigated_at" if payload.state == "investigating" else "resolved_at"] = now
        conn.execute(
            update(alerts)
            .where(alerts.c.workspace_id == workspace_id, alerts.c.id == alert_id)
            .values(**values)
        )
        conn.execute(
            alert_events.insert().values(
                workspace_id=workspace_id,
                alert_id=alert_id,
                action=payload.state,
                details={
                    "actor": str(user["id"]),
                    "investigator": str(assignee),
                    "notes": payload.notes,
                    "evidence_reference": payload.evidence_reference,
                    "timestamp": now.isoformat(),
                    "previous_state": current["state"],
                },
            )
        )
        return {"state": payload.state}
