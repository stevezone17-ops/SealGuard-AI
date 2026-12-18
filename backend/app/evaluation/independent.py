"""Frozen, bounded simulator evaluation; labels never enter monitoring engines."""

import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from statistics import mean

from app.services.alerts import Alerts
from app.services.diagnostics import diagnose
from app.services.priorities import prioritize
from app.services.simulator import SimulationConfig, Simulator
from app.services.twin import LIMITS

ROOT = Path(__file__).resolve().parents[3]
BASE = "52822cbe3dc5588ae65d75f28cfe1dc7b846636e"
CATALOG = {
    "normal": "normal",
    "pressure": "pressure",
    "temperature": "overheating",
    "flow": "pump_degradation",
    "leakage": "leakage",
    "vibration": "vibration",
    "combined": "combined",
    "communication_loss": "communication_loss",
    "communication_recovery": "communication_loss",
    "missing": "sensor_malfunction",
    "stale": "normal",
    "conflicting": "normal",
    "noise": "normal",
    "transient": "normal",
    "unsupported": "normal",
}


def frozen_baseline():
    from app.evaluation.frozen_alerts import Alerts as FrozenAlerts

    source = (Path(__file__).parent / "frozen_alerts.py").read_bytes()
    return FrozenAlerts, hashlib.sha256(source).hexdigest()


def intervals(flags):
    result = []
    start = None
    for tick, active in enumerate([*flags, False]):
        if active and start is None:
            start = tick
        if not active and start is not None:
            result.append((start, tick))
            start = None
    return result


def metrics(truth, history, start):
    tp = fp = fn = tn = duplicate = 0
    delays, recoveries = [], []
    for rule, flags in truth.items():
        events = intervals(flags)
        incidents = [a for a in history if a["rule"] == rule]
        matched = set()
        for left, right in events:
            candidates = [
                (i, a)
                for i, a in enumerate(incidents)
                if i not in matched and left <= (a["event_time"] - start).total_seconds() < right
            ]
            if candidates:
                i, alert = candidates[0]
                matched.add(i)
                tp += 1
                duplicate += max(0, len(candidates) - 1)
                delays.append((alert["event_time"] - start).total_seconds() - left)
                if alert["resolved_at"] is not None and right < len(flags):
                    recoveries.append((alert["resolved_at"] - start).total_seconds() - right)
            else:
                fn += 1
        fp += len(incidents) - len(matched)
        if not events and not incidents:
            tn += 1  # one negative opportunity per scenario/rule, not every quiet sample
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "duplicates": duplicate,
        "detection_delays_s": delays,
        "recovery_delays_s": recoveries,
    }


def run(enhanced_factory=None):
    baseline, digest = frozen_baseline()
    aggregate = {key: [] for key in ("phase5", "phase8_priority", "enhanced")}
    results = []
    start = datetime(2026, 1, 1, tzinfo=UTC)
    for scenario, simulator_scenario in CATALOG.items():
        for seed in (8101, 9209):
            config = SimulationConfig(
                seconds=90,
                onset=15,
                recovery=None if scenario == "communication_loss" else 65,
                scenario=simulator_scenario,
                severity=0.9,
                seed=seed,
                noise=3 if scenario == "noise" else 0.65,
            )
            simulator = Simulator(config, "evaluation", start)
            simulator.transition("start")
            engines = {"phase5": baseline(), "phase8_priority": Alerts()}
            if enhanced_factory:
                engines["enhanced"] = enhanced_factory()
            truth = {key: [] for key in (*LIMITS, "communication_loss")}
            rows = []
            samples = {key: {"tp": 0, "fp": 0, "fn": 0, "tn": 0} for key in engines}
            last_contact = None
            diagnostic_samples = []
            for tick in range(90):
                now = start + timedelta(seconds=tick)
                events = simulator.step()
                modified = []
                for event in events:
                    changes = {}
                    if scenario == "stale" and tick >= 15:
                        changes["event_time"] = event.event_time - timedelta(seconds=30)
                    if scenario == "conflicting" and tick >= 15 and event.sensor_id == "pressure":
                        changes["value"] = 160.0
                    if (
                        scenario == "transient"
                        and tick in (25, 50)
                        and event.sensor_id == "pressure"
                    ):
                        changes["value"] = 170.0
                    event = event.model_copy(update=changes)
                    modified.append(event)
                    rows.append(
                        {
                            "code": event.sensor_id,
                            "unit": event.unit,
                            "quality": event.quality,
                            "value": event.value,
                            "event_time": event.event_time,
                        }
                    )
                    if (now - event.event_time).total_seconds() < 8:
                        last_contact = now
                expected = {
                    key: any(
                        e.sensor_id == key
                        and e.value is not None
                        and not bounds[0] <= e.value <= bounds[1]
                        for e in modified
                    )
                    for key, bounds in LIMITS.items()
                }
                expected["communication_loss"] = (
                    last_contact is not None and (now - last_contact).total_seconds() >= 8
                )
                for key in truth:
                    truth[key].append(expected[key])
                for name, engine in engines.items():
                    for event in modified:
                        engine.contact(event, now)
                        engine.observe(event)
                    engine.scan(now)
                    for rule, actual in expected.items():
                        predicted = ("hydraulic-001", rule) in engine.active
                        samples[name][
                            "tp"
                            if predicted and actual
                            else "fp"
                            if predicted
                            else "fn"
                            if actual
                            else "tn"
                        ] += 1
                if tick in (45, 75, 89):
                    result = diagnose(
                        rows[-1000:], now, {} if scenario == "unsupported" else LIMITS
                    )
                    diagnostic_samples.append(
                        {
                            "tick": tick,
                            "quality": result["evidence_quality"],
                            "symptoms": result["abnormal"],
                            "hypotheses": len(result["hypotheses"]),
                            "alternatives": len(result["alternatives"]),
                            "missing": result["missing"],
                            "stale": result["stale"],
                        }
                    )
            measured = {}
            for name, engine in engines.items():
                incidents = list(engine.history.values())
                result = metrics(truth, incidents, start)
                result["sample_level"] = samples[name]
                result["escalations"] = sum(len(a.get("priority_history", [])) for a in incidents)
                if name == "phase8_priority":
                    result["priorities"] = [
                        prioritize(
                            {
                                "rule": a["rule"],
                                "state": "resolved" if a["resolved_at"] else "open",
                                "evidence": a,
                            }
                        )["priority"]
                        for a in incidents
                    ]
                aggregate[name].append(result)
                measured[name] = result
            results.append(
                {
                    "scenario": scenario,
                    "config": config.model_dump(mode="json"),
                    "diagnostics": diagnostic_samples,
                    "metrics": measured,
                }
            )
    summary = {}
    for name, records in aggregate.items():
        if not records:
            continue
        total = {
            key: sum(r[key] for r in records)
            for key in ("tp", "fp", "fn", "tn", "duplicates", "escalations")
        }
        tp, fp, fn, tn = (total[key] for key in ("tp", "fp", "fn", "tn"))
        total.update(
            precision=tp / (tp + fp) if tp + fp else None,
            recall=tp / (tp + fn) if tp + fn else None,
            f1=2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
            false_alarm_per_negative_opportunity=fp / (fp + tn) if fp + tn else None,
            missed_event_rate=fn / (tp + fn) if tp + fn else None,
            duplicate_rate=total["duplicates"] / (tp + fp) if tp + fp else None,
        )
        for kind in ("detection", "recovery"):
            values = [v for r in records for v in r[kind + "_delays_s"]]
            total[kind + "_delay_mean_s"] = mean(values) if values else None
        total["sample_level"] = {
            key: sum(r["sample_level"][key] for r in records) for key in ("tp", "fp", "fn", "tn")
        }
        summary[name] = total
    output = {
        "baseline_commit": BASE,
        "baseline_sha256": digest,
        "rules": LIMITS,
        "seeds": [8101, 9209],
        "development_seed": 42,
        "scenario_count": len(results),
        "event_definition": "Contiguous raw reference-band exceedance episodes; silence >=8s after fresh contact. Activation must occur within episode. No grace-window tuning. Quiet scenario/rule is one negative event opportunity. Transient misses remain FN. Sample state matching is separate.",
        "limitations": [
            "Synthetic simulator symptoms, not confirmed physical fault accuracy",
            "Stale measurements can produce baseline measurement alerts; reported, not hidden",
            "Priority-only adapter preserves baseline event generation",
            "Recovery delays may be signed; no clipping",
        ],
        "summary": summary,
        "scenarios": results,
    }
    folder = ROOT / "data/phase8-acceptance"
    folder.mkdir(exist_ok=True)
    (
        folder / ("enhanced-evaluation.json" if enhanced_factory else "independent-evaluation.json")
    ).write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output


if __name__ == "__main__":
    print(json.dumps(run()["summary"], indent=2))
