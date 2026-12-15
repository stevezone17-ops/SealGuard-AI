"""Run a rollback-only PostgreSQL telemetry insert and history benchmark."""

import json
from datetime import UTC, datetime, timedelta
from statistics import median
from time import perf_counter

from sqlalchemy import select

from app.core.config import Settings
from app.core.database import Database
from app.core.schema import assets, runs, sensors, telemetry, workspaces


def benchmark(database, count=5000):
    with database.engine.connect() as connection:
        transaction = connection.begin()
        try:
            workspace = connection.scalar(
                workspaces.insert().values(name="Benchmark").returning(workspaces.c.id)
            )
            asset = connection.scalar(
                assets.insert()
                .values(workspace_id=workspace, external_id="hydraulic-001", name="Benchmark")
                .returning(assets.c.id)
            )
            sensor = connection.scalar(
                sensors.insert()
                .values(workspace_id=workspace, asset_id=asset, code="pressure", unit="bar")
                .returning(sensors.c.id)
            )
            run = connection.scalar(
                runs.insert()
                .values(workspace_id=workspace, external_id="benchmark", provenance="synthetic")
                .returning(runs.c.id)
            )
            start = datetime.now(UTC)
            started = perf_counter()
            connection.execute(
                telemetry.insert(),
                [
                    {
                        "workspace_id": workspace,
                        "asset_id": asset,
                        "sensor_id": sensor,
                        "run_id": run,
                        "sequence": seq,
                        "event_time": start + timedelta(seconds=seq),
                        "unit": "bar",
                        "quality": "observed",
                        "provenance": "synthetic",
                        "value": 100 + seq % 20,
                        "sample_hz": 1,
                    }
                    for seq in range(count)
                ],
            )
            insert_seconds = perf_counter() - started
            stmt = (
                select(telemetry.c.value)
                .where(
                    telemetry.c.workspace_id == workspace,
                    telemetry.c.asset_id == asset,
                    telemetry.c.sensor_id == sensor,
                )
                .order_by(telemetry.c.event_time.desc())
                .limit(100)
            )
            timings = []
            for _ in range(50):
                tick = perf_counter()
                assert len(connection.execute(stmt).all()) == 100
                timings.append(1000 * (perf_counter() - tick))
            return {
                "rows": count,
                "insert_seconds": round(insert_seconds, 4),
                "rows_per_second": round(count / insert_seconds, 1),
                "query_repetitions": len(timings),
                "history_p50_ms": round(median(timings), 3),
                "history_p95_ms": round(sorted(timings)[47], 3),
            }
        finally:
            transaction.rollback()


if __name__ == "__main__":
    url = Settings().database_url
    if url is None:
        raise SystemExit("Set SEALGUARD_DATABASE_URL for the benchmark")
    db = Database(url.get_secret_value())
    try:
        print(json.dumps(benchmark(db)))
    finally:
        db.close()
