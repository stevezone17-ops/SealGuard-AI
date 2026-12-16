from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from starlette.concurrency import run_in_threadpool

from app.api.assets import get_asset
from app.api.auth import CurrentUser, database, mutation
from app.api.predictions import Cycle, Measurements, predict, registry
from app.api.vision import inspect
from app.api.workspaces import grant, require
from app.core.schema import inspections, models, predictions, visual

router = APIRouter(prefix="/api/v1/workspaces/{workspace_id}", tags=["inference history"])
HISTORY = {"predictions": predictions, "inspections": visual, "models": models}


def record(workspace_id, request, user, table, result, digest, asset_id=None):
    identifier = result["model_id"]
    kind = "visual" if table is visual else "prediction"
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "inspect")
        if asset_id is not None:
            get_asset(conn, workspace_id, asset_id)
        model_id = conn.scalar(
            insert(models)
            .values(
                workspace_id=workspace_id,
                artifact_key=identifier,
                digest=digest,
                metadata={"version": result.get("version"), "kind": kind},
            )
            .on_conflict_do_nothing(constraint="uq_model_artifact")
            .returning(models.c.id)
        )
        if model_id is None:
            model_id = conn.scalar(
                select(models.c.id).where(
                    models.c.workspace_id == workspace_id,
                    models.c.artifact_key == identifier,
                    models.c.digest == digest,
                )
            )
        inspection_id = conn.scalar(
            inspections.insert()
            .values(workspace_id=workspace_id, kind=kind, asset_id=asset_id)
            .returning(inspections.c.id)
        )
        compact = {
            key: value for key, value in result.items() if key not in {"heatmap", "mask", "overlay"}
        }
        return conn.scalar(
            table.insert()
            .values(
                workspace_id=workspace_id,
                model_id=model_id,
                inspection_id=inspection_id,
                result=compact,
            )
            .returning(table.c.id)
        )


@router.post("/predict/{kind}", dependencies=[Depends(mutation)])
def inspect_tabular(
    workspace_id: UUID,
    kind: Literal["ai4i", "hydraulic", "anomaly"],
    request: Request,
    user: CurrentUser,
    payload: Measurements | Cycle,
    asset_id: UUID | None = None,
):
    require(workspace_id, request, user, "inspect")
    if isinstance(payload, Cycle) != (kind == "hydraulic"):
        raise HTTPException(422)
    identifier = (
        payload.model
        if isinstance(payload, Cycle)
        else ("ai4i" if kind == "ai4i" else "ai4i-anomaly")
    )
    result = predict(request, identifier, payload)
    result["input_values"] = payload.model_dump()
    digest = registry(request).get(identifier, {}).get("artifact_sha256")
    if not digest:
        raise HTTPException(503)
    entry = record(workspace_id, request, user, predictions, result, digest, asset_id)
    return {**result, "history_id": entry}


@router.post("/visual-inspect", dependencies=[Depends(mutation)])
async def inspect_visual(
    workspace_id: UUID,
    request: Request,
    user: CurrentUser,
    model: str = "",
    asset_id: UUID | None = None,
):
    await run_in_threadpool(require, workspace_id, request, user, "inspect")
    result = await inspect(request, model)
    entry = await run_in_threadpool(
        record, workspace_id, request, user, visual, result, result["version"], asset_id
    )
    return {**result, "history_id": entry}


@router.get("/history/{kind}")
def list_history(
    workspace_id: UUID,
    kind: Literal["predictions", "inspections", "models"],
    request: Request,
    user: CurrentUser,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    after: UUID | None = None,
):
    table = HISTORY[kind]
    stmt = select(table)
    if table in (predictions, visual):
        stmt = select(table, inspections.c.asset_id).join(
            inspections,
            (
                (table.c.workspace_id == inspections.c.workspace_id)
                & (table.c.inspection_id == inspections.c.id)
            ),
        )
    stmt = stmt.where(table.c.workspace_id == workspace_id)
    if after:
        stmt = stmt.where(table.c.id > after)
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        rows = conn.execute(stmt.order_by(table.c.id).limit(limit + 1)).mappings().all()
    return {
        "items": [dict(row) for row in rows[:limit]],
        "after": rows[limit - 1]["id"] if len(rows) > limit else None,
    }


@router.get("/history/{kind}/{identifier}")
def details(
    workspace_id: UUID,
    kind: Literal["predictions", "inspections", "models"],
    identifier: UUID,
    request: Request,
    user: CurrentUser,
):
    table = HISTORY[kind]
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        row = (
            conn.execute(
                select(table).where(table.c.workspace_id == workspace_id, table.c.id == identifier)
            )
            .mappings()
            .one_or_none()
        )
    if row is None:
        raise HTTPException(404)
    return dict(row)
