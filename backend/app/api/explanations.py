"""Workspace-scoped explanation compatibility and persisted history."""

from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import select

from app.api.auth import CurrentUser, database
from app.api.workspaces import grant
from app.core.schema import explanations, models, predictions

router = APIRouter(prefix="/api/v1/workspaces/{workspace_id}/explanations", tags=["explanations"])


@router.get("/compatibility")
def methods(workspace_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
    import sys

    from app.api.predictions import ROOT, registry

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from ml.explainability.contracts import compatibility

    return {"models": [compatibility(key, value) for key, value in registry(request).items()]}


@router.get("")
def history(workspace_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        rows = (
            conn.execute(
                select(explanations)
                .where(explanations.c.workspace_id == workspace_id)
                .order_by(explanations.c.created_at.desc(), explanations.c.id)
                .limit(100)
            )
            .mappings()
            .all()
        )
        return {"items": [dict(row) for row in rows]}


def scoped_prediction(conn, workspace_id, prediction_id):
    row = (
        conn.execute(
            select(predictions.c.result, models.c.artifact_key, models.c.digest)
            .join(
                models,
                (models.c.id == predictions.c.model_id)
                & (models.c.workspace_id == predictions.c.workspace_id),
            )
            .where(predictions.c.workspace_id == workspace_id, predictions.c.id == prediction_id)
        )
        .mappings()
        .first()
    )
    if row is None:
        raise HTTPException(404)
    return row
