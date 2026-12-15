from datetime import UTC, datetime

LIMITS = {
    "pressure": (90, 145),
    "fluid_temperature": (30, 65),
    "vibration": (0, 3.5),
    "flow": (18, 35),
}


def snapshot(records, now=None):
    now = now or datetime.now(UTC)
    current = {r.event.sensor_id: r.event for r in records}
    usable = {}
    for name, event in current.items():
        age = (now - event.event_time).total_seconds()
        if age <= max(5, 3 / event.sample_hz) and event.value is not None:
            usable[name] = event.value
    flags = [
        name
        for name, (lower, upper) in LIMITS.items()
        if name in usable and not lower <= usable[name] <= upper
    ]
    if not usable:
        state = "offline" if current else "insufficient data"
    elif len(LIMITS.keys() & usable.keys()) < len(LIMITS):
        state = "insufficient data"
    elif len(flags) >= 2:
        state = "simulated fault condition"
    elif flags:
        state = "elevated monitoring"
    else:
        state = "normal"
    return {
        "state": state,
        "flags": flags,
        "fresh_sensors": len(usable),
        "health_index": 1 - len(flags) / len(LIMITS)
        if len(LIMITS.keys() & usable.keys()) == len(LIMITS)
        else None,
    }
