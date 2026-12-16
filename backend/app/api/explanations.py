"""Workspace-scoped explanation compatibility and persisted history."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select

from app.api.auth import CurrentUser, database, mutation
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


@router.post("/{prediction_id}", dependencies=[Depends(mutation)])
def generate(workspace_id: UUID, prediction_id: UUID, request: Request, user: CurrentUser):
    import sys

    from app.api.predictions import ROOT, Measurements, registry

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import pandas as pd
    from ml.explainability.contracts import METHOD_VERSION
    from ml.explainability.tree import explain
    from ml.inference.registry import load_model
    from sqlalchemy.dialects.postgresql import insert

    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "inspect")
        row = scoped_prediction(conn, workspace_id, prediction_id)
        cached = conn.execute(
            select(explanations.c.result).where(
                explanations.c.workspace_id == workspace_id,
                explanations.c.prediction_id == prediction_id,
                explanations.c.method_version == METHOD_VERSION,
            )
        ).scalar_one_or_none()
        if cached is not None:
            return cached
        metadata = registry(request).get(row["artifact_key"], {})
        inputs = row["result"].get("input_values")
        if (
            row["artifact_key"] != "ai4i"
            or not inputs
            or metadata.get("artifact_sha256") != row["digest"]
        ):
            return {
                "status": "unavailable",
                "reason": "Missing historical inputs, unsupported model or changed artifact.",
            }
        try:
            validated = Measurements.model_validate(inputs)
            model = load_model(
                "ai4i", metadata, root=request.app.state.settings.data_root / "models"
            )
            frame = pd.DataFrame([list(validated.model_dump().values())], columns=model.features)
            result = explain(model, frame, metadata, prediction_id)
        except (ValueError, OSError, KeyError, ImportError):
            raise HTTPException(503, "Explanation unavailable") from None
        conn.execute(
            insert(explanations)
            .values(
                workspace_id=workspace_id,
                prediction_id=prediction_id,
                method_version=METHOD_VERSION,
                result=result,
            )
            .on_conflict_do_nothing(constraint="uq_explanation_version")
        )
        return result


@router.get("/global")
def global_report(workspace_id: UUID, request: Request, user: CurrentUser):
    from app.api.predictions import read_json, registry

    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
    report = read_json(request.app.state.settings.data_root / "reports/phase8-global-shap.json")
    digest = registry(request).get("ai4i", {}).get("artifact_sha256")
    if not digest or report.get("provenance", {}).get("artifact_sha256") != digest:
        return {
            "status": "unavailable",
            "reason": "Matching development explanation artifact absent.",
        }
    return report
