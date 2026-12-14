import os
from collections.abc import Callable
from threading import Event
from uuid import uuid4

import paho.mqtt.client as mqtt

from app.schemas.telemetry import Telemetry

TOPIC = "sealguard/v1/assets"
MAX_PAYLOAD = 4096


class MQTTTransport:
    def __init__(self, receive: Callable[[str, bytes], None] | None = None, qos: int = 1):
        if qos not in {0, 1}:
            raise ValueError("Supported MQTT delivery levels are 0 and 1")
        self.ready = Event()
        self.qos = qos
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, f"sealguard-{uuid4().hex}")
        self.client.username_pw_set(
            os.environ["SEALGUARD_MQTT_USERNAME"], os.environ["SEALGUARD_MQTT_PASSWORD"]
        )
        self.client.reconnect_delay_set(1, 16)
        self.client.max_queued_messages_set(256)
        self.client.on_connect = self._connected
        self.client.on_disconnect = lambda *_: self.ready.clear()
        self.client.on_subscribe = self._subscribed
        self.receive = receive
        if receive:
            self.client.on_message = lambda _, __, msg: receive(msg.topic, msg.payload)

    def _connected(self, client, _userdata, _flags, reason, _properties):
        if reason.is_failure:
            return
        if self.receive:
            client.subscribe(f"{TOPIC}/+/telemetry", self.qos)
        else:
            self.ready.set()

    def _subscribed(self, _client, _userdata, _mid, reasons, _properties):
        if reasons and all(not reason.is_failure for reason in reasons):
            self.ready.set()

    def start(self):
        self.client.connect_async("127.0.0.1", int(os.getenv("SEALGUARD_MQTT_PORT", "18883")), 15)
        self.client.loop_start()

    def publish(self, event: Telemetry):
        if not self.ready.is_set():
            return False
        payload = event.model_dump_json().encode()
        if len(payload) > MAX_PAYLOAD:
            raise ValueError("Telemetry payload exceeds the limit")
        result = self.client.publish(f"{TOPIC}/{event.asset_id}/telemetry", payload, self.qos)
        return result.rc == mqtt.MQTT_ERR_SUCCESS

    def close(self):
        self.client.disconnect()
        self.client.loop_stop()
        self.ready.clear()
