from collections import OrderedDict
from datetime import timedelta
from uuid import uuid4

from app.services.twin import LIMITS


class Alerts:
    def __init__(self, silence_seconds=8, recovery_samples=2):
        self.history = OrderedDict()
        self.active = {}
        self.streak = {}
        self.contacts = OrderedDict()
        self.recovery = {}
        self.silence = timedelta(seconds=silence_seconds)
        self.recovery_samples = recovery_samples

    def resolve(self, key, timestamp):
        previous = self.active.pop(key, None)
        if previous:
            self.history[previous]["resolved_at"] = timestamp

    def contact(self, event, received_at):
        asset = event.asset_id
        previous = self.contacts.get(asset)
        if previous and event.event_time <= previous[1]:
            return
        if received_at - event.event_time >= self.silence:
            return
        self.contacts[asset] = received_at, event.event_time
        self.contacts.move_to_end(asset)
        if len(self.contacts) > 1000:
            expired, _ = self.contacts.popitem(last=False)
            self.recovery.pop(expired, None)
        key = asset, "communication_loss"
        if key in self.active:
            self.recovery[asset] = self.recovery.get(asset, 0) + 1
            if self.recovery[asset] >= self.recovery_samples:
                self.resolve(key, received_at)
                self.recovery.pop(asset, None)

    def scan(self, now):
        for asset, (last, _) in self.contacts.items():
            key = asset, "communication_loss"
            if now - last >= self.silence:
                self.recovery.pop(asset, None)
                if key not in self.active:
                    self.open(
                        key,
                        None,
                        "",
                        now,
                        "warning",
                        f"No fresh telemetry for {self.silence.total_seconds():g} seconds.",
                    )

    def observe(self, event):
        rule = event.sensor_id
        key = event.asset_id, rule
        if rule not in LIMITS:
            return
        lower, upper = LIMITS[rule]
        if event.value is None:
            self.streak.pop(key, None)
            return
        abnormal = not lower <= event.value <= upper
        if not abnormal:
            self.streak.pop(key, None)
            self.resolve(key, event.event_time)
            return
        self.streak[key] = min(3, self.streak.get(key, 0) + 1)
        if self.streak[key] < 3 or key in self.active:
            return
        self.open(
            key,
            event.value,
            event.unit,
            event.event_time,
            "warning",
            f"Three consecutive out-of-band {rule} observations.",
        )

    def open(self, key, value, unit, timestamp, severity, explanation):
        asset, rule = key
        identifier = uuid4().hex
        self.active[key] = identifier
        self.history[identifier] = {
            "id": identifier,
            "asset_id": asset,
            "rule": rule,
            "value": value,
            "unit": unit,
            "event_time": timestamp,
            "severity": severity,
            "explanation": explanation,
            "acknowledged": False,
            "resolved_at": None,
        }
        if len(self.history) > 512:
            expired, alert = self.history.popitem(last=False)
            expired_key = alert["asset_id"], alert["rule"]
            if self.active.get(expired_key) == expired:
                del self.active[expired_key]
