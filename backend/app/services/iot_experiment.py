"""Run bounded synthetic scenario experiments with measured local persistence."""

import argparse
import json
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import psutil

from app.services.mqtt import TOPIC
from app.services.simulator import Scenario, SimulationConfig, Simulator
from app.services.telemetry import Ingestion
from app.services.telemetry_store import TelemetryStore


def experiment(scenario, seed, assets, *, duration=40, paced=False):
    start = datetime.now(UTC)
    config = SimulationConfig(
        assets=assets, seconds=duration, scenario=scenario, seed=seed, onset=5
    )
    simulator = Simulator(config, "heldout", start)
    simulator.transition("start")
    ingest = Ingestion()
    with TemporaryDirectory() as directory:
        database = Path(directory) / "telemetry.sqlite3"
        ingest.repository = TelemetryStore(database)
        latencies = []
        started = time.perf_counter()
        cpu = time.process_time()
        process = psutil.Process()
        first_bytes = database.stat().st_size
        peak_rss = process.memory_info().rss
        for second in range(duration):
            if paced:
                time.sleep(max(0, started + second - time.perf_counter()))
            event_clock = start + timedelta(seconds=second)
            for event in simulator.step():
                tick = time.perf_counter()
                topic = f"{TOPIC}/{event.asset_id}/telemetry"
                ingest.accept(topic, event.model_dump_json().encode(), now=event_clock)
                latencies.append(time.perf_counter() - tick)
            ingest.alerts.scan(event_clock)
            peak_rss = max(peak_rss, process.memory_info().rss)
        if paced:
            time.sleep(max(0, started + duration - time.perf_counter()))
        elapsed = time.perf_counter() - started
        cpu = time.process_time() - cpu
        accepted = ingest.counters["accepted"]
        delays = {}
        false_alerts = 0
        expected_rule = "communication_loss" if scenario == Scenario.LINK else None
        for alert in ingest.alerts.history.values():
            delay = (alert["event_time"] - start).total_seconds() - config.onset
            matched = (
                scenario != Scenario.NORMAL
                and delay >= 0
                and (alert["rule"] == "communication_loss") == bool(expected_rule)
            )
            if matched:
                delays.setdefault(alert["asset_id"], delay)
            else:
                false_alerts += 1
        return {
            "scenario": scenario,
            "seed": seed,
            "assets": assets,
            "accepted": accepted,
            "messages_per_second": round(accepted / elapsed, 1),
            "p95_processing_ms": round(
                sorted(latencies)[int(0.95 * (len(latencies) - 1))] * 1000, 3
            ),
            "cpu_seconds": round(cpu, 3),
            "cpu_pct_of_one_core": round(100 * cpu / elapsed, 2),
            "wall_seconds": round(elapsed, 3),
            "peak_rss_bytes": peak_rss,
            "db_bytes": database.stat().st_size,
            "db_growth_bytes": database.stat().st_size - first_bytes,
            "alerted_assets": len(delays),
            "false_alerts": false_alerts,
            "matched_delays_s": list(delays.values()),
            "earliest_delay_s": min(delays.values(), default=None)
            if scenario != Scenario.NORMAL
            else None,
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paced", action="store_true")
    options = parser.parse_args()
    print(
        json.dumps(
            [experiment(Scenario.NORMAL, 127, 4, duration=60, paced=True)]
            if options.paced
            else [
                experiment(scenario, seed, assets)
                for scenario in (Scenario.NORMAL, Scenario.COMBINED, Scenario.LINK)
                for seed in (127, 241)
                for assets in (1, 4)
            ],
            indent=2,
        )
    )
