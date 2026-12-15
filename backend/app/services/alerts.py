from collections import OrderedDict
from uuid import uuid4

from app.services.twin import LIMITS


class Alerts:
    def __init__(self):
        self.history = OrderedDict()
        self.active = {}
        self.streak = {}

    def observe(self, event):
        rule = event.sensor_id
        key = event.asset_id, rule
        if rule not in LIMITS:
            return
        lower, upper = LIMITS[rule]
        abnormal = event.value is None or not lower <= event.value <= upper
        if not abnormal:
            self.streak.pop(key, None)
            previous = self.active.pop(key, None)
            if previous:
                self.history[previous]["resolved_at"] = event.event_time
            return
        self.streak[key] = min(3, self.streak.get(key, 0) + 1)
        if self.streak[key] < 3 or key in self.active:
            return
        identifier = uuid4().hex
        self.active[key] = identifier
        self.history[identifier] = {
            "id": identifier,
            "asset_id": event.asset_id,
            "rule": rule,
            "value": event.value,
            "unit": event.unit,
            "event_time": event.event_time,
            "severity": "data quality" if event.value is None else "warning",
            "explanation": f"Three consecutive abnormal or missing {rule} observations.",
            "acknowledged": False,
            "resolved_at": None,
        }
        if len(self.history) > 512:
            expired, alert = self.history.popitem(last=False)
            expired_key = alert["asset_id"], alert["rule"]
            if self.active.get(expired_key) == expired:
                del self.active[expired_key]
