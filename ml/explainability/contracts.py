"""Versioned explanation contracts; no arbitrary artifact paths or executable inputs."""

from datetime import UTC, datetime

METHOD_VERSION = "phase8-v1"
LIMITATIONS = [
    "Attribution describes model behavior, not causation or a physical diagnosis.",
    "Correlated features can redistribute attribution; the reference affects results.",
    "Raw margins are not calibrated probabilities.",
]


def compatibility(identifier, metadata):
    supported = identifier == "ai4i" and metadata.get("family") == "xgboost"
    return {
        "model_id": identifier,
        "model_version": metadata.get("version"),
        "status": "supported" if supported else "unsupported",
        "method": "xgboost-treeshap" if supported else None,
        "output_space": "raw_margin" if supported else None,
        "reason": "Binary AI4I XGBoost only; other architectures require a validated adapter.",
        "method_version": METHOD_VERSION,
    }


def envelope(identifier, metadata, prediction_id, duration_ms, status="unavailable"):
    return {
        **compatibility(identifier, metadata),
        "status": status,
        "prediction_id": str(prediction_id),
        "input_feature_contract": metadata.get("features", []),
        "output_target": metadata.get("target"),
        "reference": "Training tree-path cover statistics embedded in the frozen booster",
        "contribution_units": "raw model margin (log-odds for binary logistic objective)",
        "generated_at": datetime.now(UTC).isoformat(),
        "duration_ms": duration_ms,
        "provenance": {
            key: metadata.get(key)
            for key in ("artifact_sha256", "source_sha256", "split_sha256", "preprocessing")
        },
        "limitations": LIMITATIONS,
    }
