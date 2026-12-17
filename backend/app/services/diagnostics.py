"""Timestamp-bounded descriptive evidence, never a confirmed physical diagnosis."""

from collections import defaultdict
from datetime import timedelta
from math import isfinite, sqrt
from statistics import mean, pstdev
from time import perf_counter

RULE_VERSION = "diagnostic-v1"
EXPECTED = {"pressure": "bar", "flow": "L/min", "fluid_temperature": "degC", "vibration": "mm/s"}


def diagnose(rows, now, bounds, freshness_seconds=10, window_seconds=300):
    started = perf_counter()
    grouped = defaultdict(dict)
    for row in rows[:1000]:
        stamp = row["event_time"]
        if now - timedelta(seconds=window_seconds) <= stamp <= now:
            grouped[row["code"]][stamp] = row
    summaries, abnormal, missing, stale = {}, [], [], []
    aligned = {}
    for code, unit in EXPECTED.items():
        records = sorted(grouped[code].values(), key=lambda row: row["event_time"])
        if not records:
            missing.append(code)
            continue
        last = records[-1]
        if (now - last["event_time"]).total_seconds() > freshness_seconds:
            stale.append(code)
            continue
        usable = [
            row
            for row in records
            if row["quality"] == "observed"
            and row["unit"] == unit
            and row["value"] is not None
            and isfinite(row["value"])
        ]
        if not usable or last not in usable:
            missing.append(code)
            continue
        values = [row["value"] for row in usable]
        elapsed = (usable[-1]["event_time"] - usable[0]["event_time"]).total_seconds()
        rate = (values[-1] - values[0]) / elapsed if elapsed else None
        configured = bounds.get(code)
        outside = configured is not None and (
            (configured[0] is not None and values[-1] < configured[0])
            or (configured[1] is not None and values[-1] > configured[1])
        )
        duration = 0.0
        if outside:
            abnormal.append(code)
            for previous in reversed(usable):
                value = previous["value"]
                if not (
                    (configured[0] is not None and value < configured[0])
                    or (configured[1] is not None and value > configured[1])
                ):
                    break
                duration = (last["event_time"] - previous["event_time"]).total_seconds()
        summaries[code] = {
            "count": len(values),
            "latest": values[-1],
            "unit": unit,
            "timestamp": last["event_time"].isoformat(),
            "mean": mean(values),
            "std": pstdev(values),
            "rate_per_second": rate,
            "trend": "unknown"
            if rate is None
            else "rising"
            if rate > 0
            else "falling"
            if rate < 0
            else "flat",
            "threshold_duration_seconds": duration,
            "bounds": configured,
            "baseline_first_half_mean": mean(values[: max(1, len(values) // 2)]),
        }
        aligned[code] = {row["event_time"]: row["value"] for row in usable}
    correlations = []
    if "pressure" in aligned and "flow" in aligned:
        stamps = sorted(aligned["pressure"].keys() & aligned["flow"].keys())
        if len(stamps) >= 3:
            x = [aligned["pressure"][stamp] for stamp in stamps]
            y = [aligned["flow"][stamp] for stamp in stamps]
            numerator = sum((a - mean(x)) * (b - mean(y)) for a, b in zip(x, y, strict=True))
            denominator = sqrt(
                sum((a - mean(x)) ** 2 for a in x) * sum((b - mean(y)) ** 2 for b in y)
            )
            correlations.append(
                {
                    "pair": ["pressure", "flow"],
                    "samples": len(stamps),
                    "pearson": numerator / denominator if denominator else None,
                    "alignment": "exact timestamps; no interpolation",
                }
            )
    state = (
        "stale"
        if stale
        else "missing"
        if missing
        else "limited"
        if any(row["count"] < 3 for row in summaries.values())
        else "sufficient"
    )
    if "pressure" in abnormal and "flow" not in abnormal and "flow" in summaries:
        state = "conflicting"
    if summaries and not any(code in bounds for code in summaries):
        state = "unsupported_operating_conditions"
    return {
        "rule_version": RULE_VERSION,
        "generated_at": now.isoformat(),
        "observations": summaries,
        "abnormal": abnormal,
        "missing": missing,
        "stale": stale,
        "evidence_quality": state,
        "correlations": correlations,
        "hypotheses": [f"Review {code} deviation; cause unconfirmed" for code in abnormal],
        "alternatives": ["Sensor error", "Changed operating conditions", "Telemetry delay"],
        "human_review": "Qualified review required before physical action",
        "limitations": [
            "Correlation is not causation",
            "No interpolation; no seal degradation diagnosis",
            "Reference window mean is descriptive, not a healthy operating baseline",
        ],
        "duration_ms": (perf_counter() - started) * 1000,
    }
