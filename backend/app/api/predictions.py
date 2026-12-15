"""Local benchmark model inventory and prediction routes."""

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from app.api.auth import research_inference

router = APIRouter(prefix="/api/v1", tags=["models"])
ROOT = Path(__file__).resolve().parents[3]
WITHHELD = {
    "hydraulic-cooler": "Cooler condition 100 was absent in training.",
    "hydraulic-accumulator": "Held-out performance was insufficient for prediction.",
}
PUBLIC = {
    "ai4i",
    "ai4i-anomaly",
    "hydraulic-valve",
    "hydraulic-pump-leakage",
    "hydraulic-cooler",
    "hydraulic-accumulator",
    "hydraulic-anomaly",
}


class Measurements(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    product_type: Literal["L", "M", "H"]
    air_temperature_k: Annotated[float, Field(gt=0, le=1000)]
    process_temperature_k: Annotated[float, Field(gt=0, le=1000)]
    rotational_speed_rpm: Annotated[int, Field(ge=0, le=100000)]
    torque_nm: Annotated[float, Field(ge=0, le=10000)]
    tool_wear_min: Annotated[int, Field(ge=0, le=100000)]


class Cycle(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    model: Literal[
        "hydraulic-valve", "hydraulic-pump-leakage", "hydraulic-cooler", "hydraulic-accumulator"
    ]
    cycle_id: Annotated[int, Field(ge=1, le=2205)]


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}


def registry(request: Request) -> dict:
    return read_json(request.app.state.settings.data_root / "models" / "registry.json")


def model_info(identifier: str, row: dict) -> dict:
    test = row.get("test", {})
    limitation = WITHHELD.get(identifier, row.get("limitation"))
    return {
        "id": identifier,
        "status": "unavailable" if not row or identifier in WITHHELD else "ready",
        "family": row.get("family"),
        "version": row.get("version"),
        "dataset": row.get("dataset"),
        "target": row.get("target"),
        "classes": row.get("supported_classes", []),
        "limitation": limitation,
        "macro_f1": test.get("macro_f1"),
        "balanced_accuracy": test.get("balanced_accuracy"),
        "confusion_matrix": test.get("confusion_matrix"),
        "evaluation_classes": test.get("classes"),
    }


@router.get("/models")
@router.get("/models/status")
def models(request: Request) -> list[dict]:
    entries = registry(request)
    return [model_info(key, entries.get(key, {})) for key in sorted(PUBLIC)]


@router.get("/models/explanations")
def explanations(request: Request) -> dict:
    report = read_json(request.app.state.settings.data_root / "reports/ai4i-explanations.json")
    return {key: report[key] for key in ("method", "global", "sample_count") if key in report}


@router.get("/models/hydraulic/samples")
def samples(request: Request) -> list[int]:
    path = request.app.state.settings.data_root / "processed/hydraulic/split.json"
    split = read_json(path)
    return [
        int(row["identifier"])
        for row in split.get("assignments", [])
        if row["split"] == "validation"
    ][:12]


@router.get("/models/{model_id}")
def metadata(request: Request, model_id: str) -> dict:
    if model_id not in PUBLIC:
        raise HTTPException(404)
    return model_info(model_id, registry(request).get(model_id, {}))


def predict(request: Request, identifier: str, values: Measurements | Cycle) -> dict:
    tick = perf_counter()
    entry = registry(request).get(identifier)
    if not entry or identifier in WITHHELD:
        raise HTTPException(503)
    try:
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        import pandas as pd
        from ml.evaluation.calibration import category, score
        from ml.evaluation.explain import tree_contributions
        from ml.inference.registry import load_model

        data_root = request.app.state.settings.data_root
        model = load_model(identifier, entry, root=data_root / "models")
        if isinstance(values, Cycle):
            if values.cycle_id not in samples(request):
                raise HTTPException(422)
            frame = pd.read_csv(
                data_root / "processed/hydraulic/validation-features.csv", index_col=0
            ).loc[[values.cycle_id], model.features]
        else:
            frame = pd.DataFrame([list(values.model_dump().values())], columns=model.features)
        predicted, probabilities, anomaly, decision, explanation = None, None, None, None, None
        if "threshold" in entry:
            anomaly = float(model.score(frame)[0])
            predicted = int(anomaly >= entry["threshold"])
        elif policy := entry.get("calibration"):
            probability = float(score(policy, model.predict_proba(frame)[:, 1])[0])
            in_range = all(
                bounds[0] <= frame[name].iat[0] <= bounds[1]
                for name, bounds in policy["training_ranges"].items()
            )
            decision = category(probability, policy, in_range=in_range)
            if in_range:
                predicted = int(probability >= policy["elevated"])
                probabilities = {"0": 1 - probability, "1": probability}
                if entry["family"] == "xgboost":
                    names = model.preprocessor.get_feature_names_out()
                    terms = tree_contributions(model, frame)[0]
                    explanation = {
                        "method": "TreeSHAP raw margin",
                        "contributions": dict(zip(names, terms[:-1].tolist(), strict=True)),
                    }
        else:
            predicted = int(model.predict(frame)[0])
            probabilities = dict(
                zip(map(str, model.classes), model.predict_proba(frame)[0].tolist(), strict=True)
            )
    except (OSError, ValueError, ImportError, KeyError) as error:
        raise HTTPException(503) from error
    return {
        "prediction_id": uuid4().hex,
        "model_id": identifier,
        "version": entry["version"],
        "predicted_class": predicted,
        "probabilities": probabilities,
        "anomaly_score": anomaly,
        "category": decision,
        "timestamp": datetime.now(UTC).isoformat(),
        "latency_ms": (perf_counter() - tick) * 1000,
        "limitation": entry["limitation"],
        "explanation": explanation,
    }


@router.post("/predictions/ai4i", dependencies=[Depends(research_inference)])
def predict_ai4i(request: Request, payload: Measurements) -> dict:
    return predict(request, "ai4i", payload)


@router.post("/predictions/hydraulic", dependencies=[Depends(research_inference)])
def predict_hydraulic(request: Request, payload: Cycle) -> dict:
    return predict(request, payload.model, payload)


@router.post("/predictions/anomaly", dependencies=[Depends(research_inference)])
def predict_anomaly(request: Request, payload: Measurements) -> dict:
    return predict(request, "ai4i-anomaly", payload)
