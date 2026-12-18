from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert

from app.api.auth import CurrentUser, database, mutation
from app.api.workspaces import grant
from app.core.schema import (
    diagnostics,
    notifications,
    recommendation_events,
    recommendations,
    work_order_activity,
    work_orders,
)

router = APIRouter(
    prefix="/api/v1/workspaces/{workspace_id}/recommendations", tags=["human recommendations"]
)


class Review(BaseModel):
    decision: Literal["accepted", "rejected", "deferred"]
    notes: str = Field(min_length=1, max_length=4000)


def scoped(conn, workspace_id, identifier):
    row = (
        conn.execute(
            select(recommendations)
            .where(
                recommendations.c.workspace_id == workspace_id, recommendations.c.id == identifier
            )
            .with_for_update()
        )
        .mappings()
        .first()
    )
    if row is None:
        raise HTTPException(404)
    return row


@router.get("")
def history(workspace_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        rows = (
            conn.execute(
                select(recommendations)
                .where(recommendations.c.workspace_id == workspace_id)
                .order_by(recommendations.c.created_at.desc())
                .limit(100)
            )
            .mappings()
            .all()
        )
        return {"items": [dict(row) for row in rows]}


@router.post("/from-diagnostic/{diagnostic_id}", dependencies=[Depends(mutation)])
def generate(workspace_id: UUID, diagnostic_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "inspect")
        source = (
            conn.execute(
                select(diagnostics).where(
                    diagnostics.c.workspace_id == workspace_id, diagnostics.c.id == diagnostic_id
                )
            )
            .mappings()
            .first()
        )
        if source is None:
            raise HTTPException(404)
        evidence = source["result"]
        result = {
            "rule_version": "recommendation-v1",
            "human_approval_required": True,
            "supporting_evidence": evidence,
            "suggestion": (
                "Review telemetry connectivity and sensor completeness "
                "before interpreting equipment condition"
            )
            if evidence["missing"] or evidence["stale"]
            else (
                "Qualified review of sensor accuracy, operating conditions "
                "and relevant inspection history"
            )
            if evidence["abnormal"]
            else "No fault-specific action supported; review routine monitoring context",
            "priority": "medium" if evidence["abnormal"] else "low",
            "alternatives": evidence["alternatives"],
            "limitations": evidence["limitations"],
            "physical_action_automatic": False,
        }
        conn.execute(
            insert(recommendations)
            .values(
                workspace_id=workspace_id,
                asset_id=source["asset_id"],
                diagnostic_id=diagnostic_id,
                result=result,
            )
            .on_conflict_do_nothing(constraint="uq_recommendation_source")
        )
        saved = dict(
            conn.execute(
                select(recommendations).where(
                    recommendations.c.workspace_id == workspace_id,
                    recommendations.c.diagnostic_id == diagnostic_id,
                )
            )
            .mappings()
            .one()
        )
        conn.execute(
            insert(notifications)
            .values(
                workspace_id=workspace_id,
                recipient_id=user["id"],
                recommendation_id=saved["id"],
                message="Maintenance recommendation awaits human review",
            )
            .on_conflict_do_nothing(constraint="uq_notification_recipient")
        )
        return saved


@router.get("/{identifier}")
def details(workspace_id: UUID, identifier: UUID, request: Request, user: CurrentUser):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "read")
        row = scoped(conn, workspace_id, identifier)
        events = (
            conn.execute(
                select(recommendation_events)
                .where(
                    recommendation_events.c.workspace_id == workspace_id,
                    recommendation_events.c.recommendation_id == identifier,
                )
                .order_by(recommendation_events.c.created_at)
                .limit(200)
            )
            .mappings()
            .all()
        )
        return {**dict(row), "events": [dict(item) for item in events]}


@router.post("/{identifier}/review", dependencies=[Depends(mutation)])
def review(
    workspace_id: UUID, identifier: UUID, request: Request, user: CurrentUser, payload: Review
):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "configure")
        row = scoped(conn, workspace_id, identifier)
        if row["state"] not in {"pending", "deferred"}:
            raise HTTPException(409)
        conn.execute(
            update(recommendations)
            .where(
                recommendations.c.id == identifier, recommendations.c.workspace_id == workspace_id
            )
            .values(state=payload.decision)
        )
        conn.execute(
            recommendation_events.insert().values(
                workspace_id=workspace_id,
                recommendation_id=identifier,
                actor_id=user["id"],
                action=payload.decision,
                notes=payload.notes,
            )
        )
        return {"state": payload.decision}


@router.post("/{identifier}/work-order", dependencies=[Depends(mutation)])
def create_order(workspace_id: UUID, identifier: UUID, request: Request, user: CurrentUser):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "configure")
        row = scoped(conn, workspace_id, identifier)
        if row["state"] != "accepted":
            raise HTTPException(409)
        if row["work_order_id"]:
            return {"id": row["work_order_id"]}
        order = conn.scalar(
            work_orders.insert()
            .values(
                workspace_id=workspace_id,
                asset_id=row["asset_id"],
                title="Review evidence-based maintenance recommendation",
                status="open",
                notes=row["result"]["suggestion"],
            )
            .returning(work_orders.c.id)
        )
        conn.execute(
            update(recommendations)
            .where(
                recommendations.c.id == identifier, recommendations.c.workspace_id == workspace_id
            )
            .values(work_order_id=order)
        )
        conn.execute(
            work_order_activity.insert().values(
                workspace_id=workspace_id,
                order_id=order,
                actor_id=user["id"],
                action="created",
                details={"recommendation_id": str(identifier)},
            )
        )
        conn.execute(
            recommendation_events.insert().values(
                workspace_id=workspace_id,
                recommendation_id=identifier,
                actor_id=user["id"],
                action="work_order",
                notes=str(order),
            )
        )
        return {"id": order}


@router.get("/notifications/inbox")
def inbox(workspace_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        rows = (
            conn.execute(
                select(notifications)
                .where(
                    notifications.c.workspace_id == workspace_id,
                    notifications.c.recipient_id == user["id"],
                )
                .order_by(notifications.c.created_at.desc())
                .limit(100)
            )
            .mappings()
            .all()
        )
        return {"items": [dict(row) for row in rows]}


@router.post("/notifications/{notification_id}/read", dependencies=[Depends(mutation)])
def mark_read(workspace_id: UUID, notification_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "read")
        found = conn.scalar(
            update(notifications)
            .where(
                notifications.c.workspace_id == workspace_id,
                notifications.c.id == notification_id,
                notifications.c.recipient_id == user["id"],
            )
            .values(read=True)
            .returning(notifications.c.id)
        )
        if found is None:
            raise HTTPException(404)
        return {"read": True}


class EvidenceRequest(BaseModel):
    prediction_id: UUID | None = None
    visual_id: UUID | None = None
    diagnostic_id: UUID | None = None


@router.post("/from-evidence", dependencies=[Depends(mutation)])
def from_evidence(
    workspace_id: UUID, request: Request, user: CurrentUser, payload: EvidenceRequest
):
    import hashlib
    import json
    from datetime import UTC, datetime

    from app.core.schema import explanations, inspections, predictions, visual
    from app.services.recommendation_adapters import adapt

    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "inspect")
        sources = []
        for identifier, table, kind in [
            (payload.prediction_id, predictions, "model"),
            (payload.visual_id, visual, "visual"),
            (payload.diagnostic_id, diagnostics, "diagnostic"),
        ]:
            if identifier is None:
                continue
            if kind == "diagnostic":
                query = select(table)
            else:
                query = select(table, inspections.c.asset_id).join(
                    inspections,
                    (inspections.c.id == table.c.inspection_id)
                    & (inspections.c.workspace_id == table.c.workspace_id),
                )
            source = (
                conn.execute(
                    query.where(table.c.workspace_id == workspace_id, table.c.id == identifier)
                )
                .mappings()
                .first()
            )
            if source is None:
                raise HTTPException(404)
            source = {**dict(source), "kind": kind}
            if kind == "model":
                source["explanation"] = (
                    conn.scalar(
                        select(explanations.c.result)
                        .where(
                            explanations.c.workspace_id == workspace_id,
                            explanations.c.prediction_id == identifier,
                        )
                        .order_by(explanations.c.created_at.desc())
                        .limit(1)
                    )
                    or {}
                )
            sources.append(source)
        result = adapt(sources, datetime.now(UTC))
        if result["status"] != "supported":
            return result
        key = hashlib.sha256(
            json.dumps(payload.model_dump(mode="json"), sort_keys=True).encode()
        ).hexdigest()
        conn.execute(
            insert(recommendations)
            .values(
                workspace_id=workspace_id,
                asset_id=sources[0]["asset_id"],
                diagnostic_id=None,
                source_key=key,
                result=result,
            )
            .on_conflict_do_nothing()
        )
        saved = (
            conn.execute(
                select(recommendations).where(
                    recommendations.c.workspace_id == workspace_id,
                    recommendations.c.source_key == key,
                )
            )
            .mappings()
            .first()
        )
        if saved is None and payload.diagnostic_id:
            saved = (
                conn.execute(
                    select(recommendations).where(
                        recommendations.c.workspace_id == workspace_id,
                        recommendations.c.diagnostic_id == payload.diagnostic_id,
                    )
                )
                .mappings()
                .first()
            )
        conn.execute(
            insert(notifications)
            .values(
                workspace_id=workspace_id,
                recipient_id=user["id"],
                recommendation_id=saved["id"],
                message="Evidence recommendation awaits human review",
            )
            .on_conflict_do_nothing(constraint="uq_notification_recipient")
        )
        return dict(saved)
