import os
from datetime import UTC, datetime
from queue import Queue

import pytest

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
