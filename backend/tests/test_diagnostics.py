from datetime import UTC, datetime, timedelta

from app.services.diagnostics import EXPECTED, diagnose


def test_evidence_missing_stale_conflicting_and_correlations():
    now = datetime.now(UTC)
    assert diagnose([], now, {})["evidence_quality"] == "missing"
    rows = [
        {
            "code": code,
            "unit": unit,
            "value": 100
            if code == "pressure"
            else 25
            if code == "flow"
            else 40
            if code == "fluid_temperature"
            else 1,
            "quality": "observed",
            "event_time": now - timedelta(seconds=step),
        }
        for code, unit in EXPECTED.items()
        for step in (0, 1, 2)
    ]
    bounds = {
        "pressure": (90, 145),
        "flow": (18, 35),
        "fluid_temperature": (30, 65),
        "vibration": (0, 3.5),
    }
    assert diagnose(rows, now, bounds)["evidence_quality"] == "sufficient"
    for row in rows:
        if row["code"] == "pressure":
            row["value"] = 160
    result = diagnose(rows, now, bounds)
    assert result["evidence_quality"] == "conflicting"
    assert result["observations"]["pressure"]["threshold_duration_seconds"] == 2
    assert result["correlations"][0]["pearson"] is None
    assert diagnose(rows, now + timedelta(seconds=20), bounds)["evidence_quality"] == "stale"
    assert diagnose(rows, now, {})["evidence_quality"] == "unsupported_operating_conditions"


def test_latest_missing_observation_abstains_without_interpolation():
    now = datetime.now(UTC)
    row = {
        "code": "pressure",
        "unit": "bar",
        "value": None,
        "quality": "missing",
        "event_time": now,
    }
    result = diagnose([row], now, {"pressure": (90, 145)})
    assert "pressure" in result["missing"]
    assert "pressure" not in result["abnormal"]
