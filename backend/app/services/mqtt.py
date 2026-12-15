import json
import os
from collections.abc import Callable
from threading import Event
from time import monotonic
from uuid import uuid4

import paho.mqtt.client as mqtt

from app.schemas.telemetry import Telemetry

TOPIC = "sealguard/v1/assets"
PUBLISHERS = "sealguard/v1/publishers"
MAX_PAYLOAD = 4096


class MQTTTransport:
    def __init__(self, receive: Callable[[str, bytes], None] | None = None, qos: int = 1):
        if qos not in {0, 1}:
            raise ValueError("Supported MQTT delivery levels are 0 and 1")
        self.ready = Event()
        self.qos = qos
        self.identifier = uuid4().hex
        self.status_topic = f"{PUBLISHERS}/{self.identifier}/status"
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, f"sealguard-{self.identifier}")
        self.client.username_pw_set(
            os.environ["SEALGUARD_MQTT_USERNAME"], os.environ["SEALGUARD_MQTT_PASSWORD"]
        )
        self.client.reconnect_delay_set(1, 16)
        self.client.max_queued_messages_set(256)
        self.client.on_connect = self._connected
        self.client.on_disconnect = self._disconnected
        self.client.on_subscribe = self._subscribed
        self.receive = receive
        self.offline_since = None
        self.last_reconnect_ms = None
        self.reconnections = 0
        if receive:
            self.client.on_message = lambda _, __, msg: receive(msg.topic, msg.payload)
        else:
            self.client.will_set(self.status_topic, self.status_payload("lost"), qos=1, retain=True)

    def status_payload(self, state):
        return json.dumps({"version": 1, "publisher_id": self.identifier, "state": state})

    def _disconnected(self, *_):
        if self.ready.is_set():
            self.offline_since = monotonic()
        self.ready.clear()

    def _mark_ready(self):
        if self.offline_since is not None:
            self.last_reconnect_ms = (monotonic() - self.offline_since) * 1000
            self.reconnections += 1
            self.offline_since = None
        self.ready.set()

    def _connected(self, client, _userdata, _flags, reason, _properties):
        if reason.is_failure:
            return
        if self.receive:
            client.subscribe(f"{TOPIC}/+/telemetry", self.qos)
        else:
            client.publish(self.status_topic, self.status_payload("online"), qos=1, retain=True)
            self._mark_ready()

    def _subscribed(self, _client, _userdata, _mid, reasons, _properties):
        if reasons and all(not reason.is_failure for reason in reasons):
            self._mark_ready()

    def start(self):
        self.client.connect_async("127.0.0.1", int(os.getenv("SEALGUARD_MQTT_PORT", "18883")), 15)
        self.client.loop_start()

    def publish(self, event: Telemetry):
        return self._send(f"{TOPIC}/{event.asset_id}/telemetry", event.model_dump_json().encode())

    def publish_event(self, asset_id: str, run_id: str, kind: str):
        return self._send(
            f"{TOPIC}/{asset_id}/events",
            json.dumps(
                {"version": 1, "asset_id": asset_id, "run_id": run_id, "kind": kind}
            ).encode(),
        )

    def _send(self, topic, payload):
        if not self.ready.is_set():
            return False
        if len(payload) > MAX_PAYLOAD:
            raise ValueError("Telemetry payload exceeds the limit")
        result = self.client.publish(topic, payload, self.qos)
        return result.rc == mqtt.MQTT_ERR_SUCCESS

    def close(self):
        if not self.receive and self.ready.is_set():
            info = self.client.publish(
                self.status_topic, self.status_payload("stopped"), qos=1, retain=True
            )
            try:
                info.wait_for_publish(timeout=2)
            except RuntimeError:
                pass
        self.client.disconnect()
        self.client.loop_stop()
        self.ready.clear()
