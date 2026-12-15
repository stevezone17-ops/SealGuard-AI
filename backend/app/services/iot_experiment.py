"""Run bounded synthetic scenario experiments with measured local persistence."""

import json
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from app.services.mqtt import TOPIC
from app.services.simulator import Scenario, SimulationConfig, Simulator
from app.services.telemetry import Ingestion
from app.services.telemetry_store import TelemetryStore


def experiment(scenario, seed, assets):
    start = datetime.now(UTC) - timedelta(seconds=40)
    config = SimulationConfig(assets=assets, seconds=40, scenario=scenario, seed=seed, onset=5)
    simulator = Simulator(config, "heldout", start)
    simulator.transition("start")
    ingest = Ingestion()
    with TemporaryDirectory() as directory:
        database = Path(directory) / "telemetry.sqlite3"
        ingest.repository = TelemetryStore(database)
        latencies = []
        started = time.perf_counter()
        cpu = time.process_time()
        while simulator.state == "running":
            for event in simulator.step():
                tick = time.perf_counter()
                topic = f"{TOPIC}/{event.asset_id}/telemetry"
                ingest.accept(topic, event.model_dump_json().encode())
                latencies.append(time.perf_counter() - tick)
        elapsed = time.perf_counter() - started
        cpu = time.process_time() - cpu
        accepted = ingest.counters["accepted"]
        delays = {}
        for alert in ingest.alerts.history.values():
            delay = (alert["event_time"] - start).total_seconds() - config.onset
            if delay >= 0:
                delays.setdefault(alert["asset_id"], delay)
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
            "db_bytes": database.stat().st_size,
            "alerted_assets": len(delays),
            "earliest_delay_s": min(delays.values(), default=None)
            if scenario != Scenario.NORMAL
            else None,
        }


if __name__ == "__main__":
    print(
        json.dumps(
            [
                experiment(scenario, seed, assets)
                for scenario in (Scenario.NORMAL, Scenario.COMBINED, Scenario.LINK)
                for seed in (127, 241)
                for assets in (1, 4)
            ],
            indent=2,
        )
    )
