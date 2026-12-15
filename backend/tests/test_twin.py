from datetime import UTC, datetime, timedelta

from app.schemas.telemetry import ReceivedTelemetry
from app.services.simulator import SimulationConfig, Simulator
from app.services.twin import snapshot


def test_twin_infers_state_from_measurements_and_freshness():
    now = datetime.now(UTC)
    simulator = Simulator(SimulationConfig(noise=0), "test", now)
    simulator.transition("start")
    records = [ReceivedTelemetry(event=event) for event in simulator.step()]
    assert snapshot(records, now)["health_index"] == 1
    assert snapshot(records, now + timedelta(seconds=6))["state"] == "offline"
    for index, record in enumerate(records):
        if record.event.sensor_id == "pressure":
            records[index] = ReceivedTelemetry(event=record.event.model_copy(update={"value": 160}))
    assert snapshot(records, now)["state"] == "elevated monitoring"
    assert snapshot([], now)["health_index"] is None
