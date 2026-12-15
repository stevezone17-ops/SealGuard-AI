from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.services.mqtt import TOPIC
from app.services.simulator import SimulationConfig, Simulator
from app.services.telemetry import Ingestion


def test_validation_dedup_and_event_order():
    app = create_app()
    service = app.state.iot
    generator = Simulator(SimulationConfig(), "test", datetime.now(UTC) - timedelta(seconds=2))
    generator.transition("start")
    first, second = generator.step()[0], generator.step()[0]
    topic = f"{TOPIC}/{first.asset_id}/telemetry"
    for event in (second, first, first):
        service.accept(topic, event.model_dump_json().encode())
    service.accept(topic, b"invalid")
    assert dict(service.counters) == {
        "accepted": 2,
        "out_of_order": 1,
        "duplicate": 1,
        "rejected": 1,
    }
    with TestClient(app) as client:
        payload = client.get(f"/api/v1/iot/assets/{first.asset_id}").json()
        assert payload["measurements"][0]["event"]["sequence"] == 1


def test_queue_backpressure():
    service = Ingestion(capacity=1)
    assert service.enqueue("topic", b"sample")
    assert not service.enqueue("topic", b"sample")
    assert not service.enqueue("topic", bytes(4097))


def test_controls_validate_body_and_environment(tmp_path):
    endpoint = "/api/v1/iot/simulation"
    app = create_app(Settings(environment="development", data_root=tmp_path))
    with TestClient(app) as client:
        assert client.post(endpoint, content="bad").status_code == 415
        assert client.post(endpoint, json={"action": "bad"}).status_code == 422
        assert client.post(endpoint, json={"untrusted": "x" * 4096}).status_code == 413
        assert client.post(endpoint, json={"action": "start"}).json()["state"] == "running"
        assert client.post(endpoint, json={"action": "pause"}).json()["state"] == "paused"
        assert client.post(endpoint, json={"action": "reset"}).json()["state"] == "idle"
    with TestClient(create_app(Settings(environment="test", data_root=tmp_path))) as client:
        assert client.post(endpoint, json={"action": "start"}).status_code == 403
