from datetime import UTC, datetime, timedelta

from app.services.alerts import Alerts
from app.services.mqtt import TOPIC
from app.services.simulator import SimulationConfig, Simulator
from app.services.telemetry import Ingestion


def test_alert_deduplication_and_resolution():
    simulator = Simulator(SimulationConfig(noise=0), "alerts", datetime.now(UTC))
    simulator.transition("start")
    pressure = simulator.step()[0]
    alerts = Alerts()
    for _ in range(5):
        alerts.observe(pressure.model_copy(update={"value": 160}))
    assert len(alerts.history) == 1
    alert = next(iter(alerts.history.values()))
    assert alert["resolved_at"] is None
    alerts.observe(pressure)
    assert alert["resolved_at"] == pressure.event_time


def test_late_payload_does_not_obscure_arrival_clock():
    now = datetime.now(UTC)
    sim = Simulator(SimulationConfig(), "late", now)
    sim.transition("start")
    event = sim.step()[0]
    ingest = Ingestion(silence_seconds=4)
    topic = f"{TOPIC}/{event.asset_id}/telemetry"
    ingest.accept(topic, event.model_dump_json().encode(), now=now)
    detected = now + timedelta(seconds=5)
    ingest.alerts.scan(detected)
    late = sim.step()[0]
    ingest.accept(topic, late.model_dump_json().encode(), now=detected)
    alert = next(iter(ingest.alerts.history.values()))
    assert alert["rule"] == "communication_loss"
    assert alert["resolved_at"] is None


def test_silence_acknowledgment_and_fresh_recovery():
    now = datetime.now(UTC)
    sim = Simulator(SimulationConfig(), "test", now)
    sim.transition("start")
    event = sim.step()[0]
    alerts = Alerts(silence_seconds=4, recovery_samples=2)
    alerts.contact(event, now)
    detected = now + timedelta(seconds=4)
    alerts.scan(detected)
    alerts.scan(detected)
    assert len(alerts.history) == 1
    alert = next(iter(alerts.history.values()))
    alert["acknowledged"] = True
    alerts.contact(event, detected)
    assert alert["resolved_at"] is None
    for seconds in (5, 6):
        timestamp = now + timedelta(seconds=seconds)
        alerts.contact(event.model_copy(update={"event_time": timestamp}), timestamp)
    assert alert["resolved_at"] == timestamp and alert["acknowledged"]
    for _ in range(4):
        alerts.observe(event.model_copy(update={"value": None, "quality": "missing"}))
    assert len(alerts.history) == 1
