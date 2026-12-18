from datetime import UTC, datetime, timedelta

from app.services.recommendation_adapters import adapt


def source(kind, now):
    result = {
        "model_id": "ai4i",
        "version": "fixture-version",
        "predicted_class": 1,
        "input_values": {"fixture": True},
        "score": 2.0,
        "threshold": 1.0,
        "explanation_metadata": {"method": "patch-distance anomaly map"},
    }
    return {
        "id": "fixture",
        "asset_id": "same-fixture-asset",
        "created_at": now,
        "kind": kind,
        "result": result,
        "explanation": {
            "status": "supported",
            "model_version": "fixture-version",
            "records": [{"fixture": True}],
        },
    }


def test_model_visual_combined_stale_and_conflicting_adapters():
    now = datetime.now(UTC)
    for kinds in [("model",), ("visual",), ("model", "visual")]:
        result = adapt([source(kind, now) for kind in kinds], now)
        assert result["status"] == "supported" and result["human_approval_required"]
        assert len(result["supporting_evidence"]) == len(kinds)
    stale = source("model", now - timedelta(hours=2))
    assert adapt([stale], now)["status"] == "abstained"
    invalid = source("model", now)
    invalid["explanation"] = {}
    assert adapt([invalid], now)["status"] == "abstained"
    invalid = source("visual", now)
    invalid["result"]["score"] = 0.0
    assert adapt([invalid], now)["conflicting_evidence"]
    invalid["asset_id"] = "other"
    assert adapt([source("model", now), invalid], now)["status"] == "abstained"
