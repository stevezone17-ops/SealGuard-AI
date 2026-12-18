import hashlib
import io
import json
import os
from threading import Event

import paho.mqtt.client as mqtt
import pytest


def test_frozen_model_loads_the_verified_bytes(tmp_path, monkeypatch):
    pytest.importorskip("torch")
    from ml.vision import evaluate

    content = b"trusted checkpoint bytes"
    (tmp_path / "model.pt").write_bytes(content)
    (tmp_path / "frozen.json").write_text(
        json.dumps({"artifact_sha256": hashlib.sha256(content).hexdigest()})
    )

    class Verified(Exception):
        pass

    def loading(source, **kwargs):
        # Replacing the file after hashing must not change the bytes deserialized.
        (tmp_path / "model.pt").write_bytes(b"replacement")
        assert isinstance(source, io.BytesIO)
        assert source.read() == content
        assert kwargs == {"weights_only": True, "map_location": "cpu"}
        raise Verified

    monkeypatch.setattr(evaluate.torch, "load", loading)
    with pytest.raises(Verified):
        evaluate.load_frozen(tmp_path)
    with pytest.raises(ValueError, match="integrity"):
        evaluate.load_frozen(tmp_path)


@pytest.mark.skipif(os.getenv("SEALGUARD_TEST_MQTT_ACL") != "1", reason="Requires ACL broker")
def test_broker_denies_outside_namespace():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, protocol=mqtt.MQTTv5)
    client.username_pw_set(
        os.environ["SEALGUARD_MQTT_USERNAME"], os.environ["SEALGUARD_MQTT_PASSWORD"]
    )
    connected, published = Event(), Event()
    reasons = []
    client.on_connect = lambda *_: connected.set()

    def acknowledged(_client, _userdata, _mid, reason, _properties):
        reasons.append(reason)
        published.set()

    client.on_publish = acknowledged
    client.connect("127.0.0.1", int(os.getenv("SEALGUARD_MQTT_PORT", "18883")), 10)
    client.loop_start()
    try:
        assert connected.wait(5)
        client.publish("unrelated/unauthorized", "probe", qos=1)
        assert published.wait(5)
        assert reasons[-1].is_failure
        published.clear()
        client.publish("sealguard/v1/assets/hydraulic-001/events", "{}", qos=1)
        assert published.wait(5)
        assert not reasons[-1].is_failure
    finally:
        client.disconnect()
        client.loop_stop()
