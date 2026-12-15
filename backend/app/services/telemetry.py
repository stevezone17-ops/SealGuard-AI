import asyncio
import logging
from collections import Counter, OrderedDict, deque
from datetime import UTC, datetime, timedelta

from pydantic import ValidationError

from app.schemas.telemetry import ReceivedTelemetry, Telemetry
from app.services.alerts import Alerts
from app.services.mqtt import MAX_PAYLOAD, TOPIC

logger = logging.getLogger(__name__)


class Ingestion:
    def __init__(self, capacity=1024, silence_seconds=8, recovery_samples=2):
        self.queue = asyncio.Queue(maxsize=capacity)
        self.counters = Counter()
        self.latest = {}
        self.seen = OrderedDict()
        self.latencies = deque(maxlen=256)
        self.streams = 0
        self.repository = None
        self.alerts = Alerts(silence_seconds, recovery_samples)

    def enqueue(self, topic, payload):
        if len(payload) > MAX_PAYLOAD:
            self.counters["oversized"] += 1
            return False
        try:
            self.queue.put_nowait((topic, payload))
        except asyncio.QueueFull:
            self.counters["backpressure"] += 1
            return False
        return True

    def accept(self, topic, payload, *, now=None):
        now = now or datetime.now(UTC)
        try:
            event = Telemetry.model_validate_json(payload)
            if topic != f"{TOPIC}/{event.asset_id}/telemetry":
                raise ValueError("topic mismatch")
            if event.event_time > now + timedelta(seconds=10):
                raise ValueError("future event")
        except (ValidationError, ValueError):
            self.counters["rejected"] += 1
            return
        identity = event.run_id, event.asset_id, event.sensor_id, event.sequence
        if identity in self.seen:
            self.counters["duplicate"] += 1
            return
        received = ReceivedTelemetry(event=event, ingested_at=now)
        if self.repository is not None and not self.repository.write([received]):
            self.counters["duplicate"] += 1
            return
        self.seen[identity] = None
        if len(self.seen) > 8192:
            self.seen.popitem(last=False)
        key = event.asset_id, event.sensor_id
        previous = self.latest.get(key)
        if key not in self.latest and len(self.latest) >= 1024:
            self.latest.pop(next(iter(self.latest)))
        if previous and previous.event.event_time > event.event_time:
            self.counters["out_of_order"] += 1
        else:
            self.latest[key] = received
            self.alerts.contact(event, received.ingested_at)
            if received.ingested_at - event.event_time < self.alerts.silence:
                self.alerts.observe(event)
        self.counters["accepted"] += 1
        self.latencies.append((received.ingested_at - event.event_time).total_seconds() * 1000)

    async def consume(self):
        while True:
            topic, payload = await self.queue.get()
            try:
                self.accept(topic, payload)
            except Exception:
                self.counters["processing_error"] += 1
                logger.exception("Telemetry processing failed")
            finally:
                self.queue.task_done()

    def asset(self, asset_id):
        return [r for (asset, _), r in self.latest.items() if asset == asset_id]
