import pytest
from pydantic import ValidationError

from app.schemas.telemetry import Telemetry


def test_contract_normalizes_offsets_and_rejects_invalid_measurements():
    payload = dict(
        version=1,
        asset_id="hydraulic-001",
        run_id="demo",
        sensor_id="pressure",
        unit="bar",
        event_time="2026-12-14T10:00:00+05:30",
        sequence=0,
        sample_hz=1,
        provenance="synthetic",
        quality="observed",
        value=250,
    )
    assert Telemetry.model_validate(payload).event_time.isoformat() == "2026-12-14T04:30:00+00:00"
    for change in (
        {"unit": "Pa"},
        {"value": float("inf")},
        {"value": None},
        {"sequence": "0"},
        {"event_time": "2026-12-14T10:00:00"},
    ):
        with pytest.raises(ValidationError):
            Telemetry.model_validate(payload | change)
