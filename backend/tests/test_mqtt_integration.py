import os
import time
from datetime import UTC, datetime
from queue import Queue
from threading import Event

import paho.mqtt.client as mqtt
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.schemas.telemetry import Telemetry
from app.services.mqtt import MQTTTransport
from app.services.simulator import SimulationConfig, Simulator


@pytest.mark.skipif(os.getenv("SEALGUARD_TEST_MQTT") != "1", reason="Requires local MQTT broker")
def test_authenticated_round_trip():
    messages = Queue()
    subscriber = MQTTTransport(lambda topic, payload: messages.put((topic, payload)))
    publisher = MQTTTransport()
    try:
        subscriber.start()
        publisher.start()
        assert subscriber.ready.wait(10) and publisher.ready.wait(10)
        simulator = Simulator(SimulationConfig(), "mqtt-test", datetime.now(UTC))
        simulator.transition("start")
        event = simulator.step()[0]
        assert publisher.publish(event)
        topic, payload = messages.get(timeout=10)
        assert topic == "sealguard/v1/assets/hydraulic-001/telemetry"
        assert Telemetry.model_validate_json(payload) == event
    finally:
        publisher.close()
        subscriber.close()


@pytest.mark.skipif(os.getenv("SEALGUARD_TEST_MQTT") != "1", reason="Requires local MQTT broker")
def test_broker_denies_anonymous_session():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    completed = Event()
    results = []

    def connected(_client, _userdata, _flags, reason, _properties):
        results.append(reason)
        completed.set()

    client.on_connect = connected
    client.connect("127.0.0.1", int(os.getenv("SEALGUARD_MQTT_PORT", "18883")), 15)
    client.loop_start()
    try:
        assert completed.wait(10)
        assert results[0].is_failure
    finally:
        client.disconnect()
        client.loop_stop()


@pytest.mark.skipif(os.getenv("SEALGUARD_TEST_MQTT") != "1", reason="Requires local MQTT broker")
def test_mqtt_backend_ingests_redelivery_once(tmp_path):
    app = create_app(Settings(environment="development", data_root=tmp_path, mqtt_enabled=True))
    publisher = MQTTTransport()
    with TestClient(app) as client:
        publisher.start()
        try:
            assert publisher.ready.wait(10) and app.state.iot_transport.ready.wait(10)
            simulator = Simulator(SimulationConfig(), "redelivery", datetime.now(UTC))
            simulator.transition("start")
            event = simulator.step()[0]
            assert publisher.publish(event) and publisher.publish(event)
            for _ in range(100):
                counters = client.get("/api/v1/iot/status").json()["counters"]
                if counters.get("duplicate"):
                    break
                time.sleep(0.05)
            assert counters.get("duplicate") == counters.get("accepted") == 1
            response = client.get("/api/v1/iot/assets/hydraulic-001/telemetry?sensor=pressure")
            assert len(response.json()["events"]) == 1
        finally:
            publisher.close()
