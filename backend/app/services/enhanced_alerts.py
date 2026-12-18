"""Versioned research lifecycle; original Alerts remains the frozen research default."""

from collections import OrderedDict

from app.services.alerts import Alerts
from app.services.twin import LIMITS


class EnhancedAlerts(Alerts):
    def __init__(self, silence_seconds=8, recovery_samples=2, cooldown_seconds=10):
        if not 0 <= cooldown_seconds <= 300:
            raise ValueError("Cooldown must be 0-300 seconds")
        super().__init__(silence_seconds, recovery_samples)
        self.cooldown_seconds = cooldown_seconds
        self.confirmations = {}
        self.observations = {}
        self.received = {}
        self.seen = OrderedDict()

    def contact(self, event, received_at):
        self.received[event.asset_id] = received_at
        super().contact(event, received_at)

    def observe(self, event):
        key = event.asset_id, event.sensor_id
        identity = event.run_id, event.asset_id, event.sensor_id, event.sequence
        if identity in self.seen:
            return
        self.seen[identity] = None
        if len(self.seen) > 8192:
            self.seen.popitem(last=False)
        if event.sensor_id not in LIMITS:
            return
        if (
            self.received.get(event.asset_id, event.event_time) - event.event_time
        ).total_seconds() >= self.silence.total_seconds():
            self.streak.pop(key, None)
            return
        if event.value is None:
            self.streak.pop(key, None)
            self.confirmations.pop(key, None)
            return
        lower, upper = LIMITS[event.sensor_id]
        width = upper - lower
        abnormal = not lower <= event.value <= upper
        self.observations[key] = (event.value, event.event_time)
        identifier = self.active.get(key)
        if identifier:
            incident = self.history[identifier]
            inside = lower + 0.05 * width <= event.value <= upper - 0.05 * width
            self.confirmations[key] = self.confirmations.get(key, 0) + 1 if inside else 0
            if self.confirmations[key] >= self.recovery_samples:
                self.resolve(key, event.event_time)
                self.confirmations.pop(key, None)
                return
            if abnormal:
                history = incident.setdefault("priority_history", [])
                previous = incident.get("priority", "medium")
                duration = (event.event_time - incident["event_time"]).total_seconds()
                deviation = max(lower - event.value, event.value - upper, 0) / width
                supporting = sum(
                    1
                    for (asset, code), (value, stamp) in self.observations.items()
                    if asset == event.asset_id
                    and (event.event_time - stamp).total_seconds() <= 5
                    and not LIMITS[code][0] <= value <= LIMITS[code][1]
                )
                proposed = (
                    "critical"
                    if deviation >= 1 or supporting >= 3
                    else "high"
                    if duration >= 10 or deviation >= 0.5 or supporting >= 2
                    else "medium"
                )
                levels = {"medium": 0, "high": 1, "critical": 2}
                if levels[proposed] > levels[previous]:
                    incident["priority"] = proposed
                    history.append(
                        {
                            "previous": previous,
                            "updated": proposed,
                            "reason": "Deviation, duration or fresh supporting measurements",
                            "value": event.value,
                            "unit": event.unit,
                            "duration_s": duration,
                            "supporting_sensors": supporting,
                            "timestamp": event.event_time.isoformat(),
                            "rule_version": "lifecycle-v1",
                        }
                    )
                elif (
                    history
                    and (event.event_time - incident["event_time"]).total_seconds()
                    < self.cooldown_seconds
                ):
                    incident["grouping_reason"] = (
                        "Unchanged repeated evidence grouped; no incident suppressed"
                    )
            return
        super().observe(event)
        identifier = self.active.get(key)
        if identifier:
            self.history[identifier].update(
                priority="medium",
                priority_history=[],
                rule_version="lifecycle-v1",
                activation_samples=3,
                recovery_samples=self.recovery_samples,
                recovery_band=[lower + 0.05 * width, upper - 0.05 * width],
                cooldown_seconds=self.cooldown_seconds,
            )
