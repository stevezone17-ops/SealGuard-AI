import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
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


def broker_observer(messages):
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(
        os.environ["SEALGUARD_MQTT_USERNAME"], os.environ["SEALGUARD_MQTT_PASSWORD"]
    )
    ready = Event()
    client.on_subscribe = lambda *_: ready.set()
    client.on_connect = lambda c, *_: c.subscribe("sealguard/v1/#", qos=1)
    client.on_message = lambda _, __, msg: messages.put(
        (msg.topic, json.loads(msg.payload), msg.retain)
    )
    client.connect("127.0.0.1", int(os.getenv("SEALGUARD_MQTT_PORT", "18883")), 15)
    client.loop_start()
    assert ready.wait(10)
    return client


def next_matching(messages, topic, state):
    deadline = time.monotonic() + 10
    while True:
        actual_topic, payload, retained = messages.get(
            timeout=max(0.01, deadline - time.monotonic())
        )
        if actual_topic == topic and (payload.get("state") or payload.get("kind")) == state:
            return retained


@pytest.mark.skipif(os.getenv("SEALGUARD_TEST_MQTT") != "1", reason="Requires local MQTT broker")
def test_retained_lifecycle_and_will():
    publisher = MQTTTransport()
    publisher.start()
    assert publisher.ready.wait(10)
    messages = Queue()
    observer = broker_observer(messages)
    try:
        assert next_matching(messages, publisher.status_topic, "online")
        assert publisher.publish_event("hydraulic-001", "fixture", "simulation_started")
        assert not next_matching(
            messages, "sealguard/v1/assets/hydraulic-001/events", "simulation_started"
        )
        publisher.close()
        assert not next_matching(messages, publisher.status_topic, "stopped")
        command = (
            "from app.services.mqtt import MQTTTransport; import time; "
            "p=MQTTTransport(); p.start(); assert p.ready.wait(10); "
            "print(p.status_topic,flush=True); time.sleep(40)"
        )
        child = subprocess.Popen([sys.executable, "-c", command], stdout=subprocess.PIPE, text=True)
        try:
            topic = child.stdout.readline().strip()
            assert topic
            next_matching(messages, topic, "online")
        finally:
            child.kill()
            child.communicate(timeout=5)
        next_matching(messages, topic, "lost")
    finally:
        observer.disconnect()
        observer.loop_stop()
        publisher.close()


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


@pytest.mark.skipif(
    os.getenv("SEALGUARD_TEST_MQTT_RESTART") != "1",
    reason="Requires control of the disposable Compose broker",
)
def test_reconnect_and_subscription_restoration(tmp_path):
    compose = Path(__file__).resolve().parents[2] / "simulation" / "compose.yml"
    docker = ["docker", "compose", "-f", str(compose)]
    project = os.getenv("SEALGUARD_TEST_MQTT_PROJECT")
    if project:
        if project != "sealguard-phase9-security":
            pytest.fail("Only the isolated Phase9 project override is permitted")
        docker += ["-p", project]

    def start_broker():
        # Docker Desktop can briefly retain its host port after an abrupt stop.
        # Retry only that explicit infrastructure error, never application failures.
        for attempt in range(3):
            result = subprocess.run(
                [*docker, "start", "mqtt"], capture_output=True, text=True, timeout=20
            )
            if result.returncode == 0:
                print(f"compose_start_attempts={attempt + 1}")
                return
            if attempt == 2 or "ports are not available" not in result.stderr:
                raise RuntimeError(
                    "Disposable broker start failed; inspect Docker port availability"
                )
            time.sleep(1)

    app = create_app(Settings(environment="development", data_root=tmp_path, mqtt_enabled=True))
    publisher = MQTTTransport()
    with TestClient(app) as client:
        publisher.start()
        try:
            assert publisher.ready.wait(10) and app.state.iot_transport.ready.wait(10)
            sim = Simulator(SimulationConfig(), "restart", datetime.now(UTC))
            sim.transition("start")
            event = sim.step()[0]
            assert publisher.publish(event)
            await_counter(client, "accepted", 1)
            for attempt in range(3):
                subprocess.run([*docker, "stop", "-t", "0", "mqtt"], check=True, timeout=20)
                await_offline(client)
                assert not publisher.publish(event)
                restart = time.monotonic()
                start_broker()
                assert publisher.ready.wait(20) and app.state.iot_transport.ready.wait(20)
                print(f"restart_to_ready_ms={(time.monotonic() - restart) * 1000:.1f}")
                print(f"subscriber_offline_ms={app.state.iot_transport.last_reconnect_ms:.1f}")
                assert publisher.publish(event)
                await_counter(client, "duplicate", attempt + 1)
            assert app.state.iot_transport.reconnections == 3
            assert publisher.publish(sim.step()[0])
            await_counter(client, "accepted", 2)
        finally:
            publisher.close()


def await_counter(client, key, value):
    for _ in range(100):
        if client.get("/api/v1/iot/status").json()["counters"].get(key, 0) >= value:
            return
        time.sleep(0.05)
    pytest.fail(f"Missing expected {key} count")


def await_offline(client):
    for _ in range(100):
        if not client.get("/api/v1/iot/status").json()["connected"]:
            return
        time.sleep(0.05)
    pytest.fail("Subscriber did not report offline")
