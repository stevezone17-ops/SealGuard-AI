"""Bounded PostgreSQL job execution with fenced leases and safe retry."""

import logging
import time
from datetime import UTC, datetime, timedelta

from sqlalchemy import and_, func, or_, select, update

from app.core.config import Settings
from app.core.database import Database
from app.core.schema import assets, jobs, telemetry, work_orders
from app.services.simulator import Scenario, SimulationConfig, Simulator

logger = logging.getLogger(__name__)


def claim(conn, now):
    expired = and_(jobs.c.state == "running", jobs.c.lease_until <= now)
    conn.execute(
        update(jobs)
        .where(expired, jobs.c.attempts >= 3)
        .values(state="failed", lease_until=None, result={"error": "Lease expired"})
    )
    pick = conn.scalar(
        select(jobs.c.id)
        .where(
            or_(and_(jobs.c.state == "queued", jobs.c.available_at <= now), expired),
            jobs.c.attempts < 3,
        )
        .order_by(jobs.c.created_at, jobs.c.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    if pick is None:
        return None
    return (
        conn.execute(
            update(jobs)
            .where(jobs.c.id == pick)
            .values(
                state="running",
                attempts=jobs.c.attempts + 1,
                lease_until=now + timedelta(seconds=60),
            )
            .returning(jobs)
        )
        .mappings()
        .one()
    )


def execute(conn, job):
    workspace = job["workspace_id"]
    if job["kind"] == "report":
        return {
            table.name: conn.scalar(
                select(func.count()).select_from(table).where(table.c.workspace_id == workspace)
            )
            for table in (assets, telemetry, work_orders)
        }
    if job["kind"] == "export":
        rows = conn.execute(
            select(telemetry.c.event_time, telemetry.c.value, telemetry.c.unit, telemetry.c.quality)
            .where(
                telemetry.c.workspace_id == workspace,
            )
            .order_by(telemetry.c.event_time.desc(), telemetry.c.id)
            .limit(200)
        )
        return {
            "measurements": [
                {**row, "event_time": row["event_time"].isoformat()} for row in rows.mappings()
            ]
        }
    if job["kind"] == "simulation":
        configuration = SimulationConfig(seconds=60, assets=2, scenario=Scenario.NORMAL)
        simulator = Simulator(configuration, job["id"].hex, datetime.now(UTC))
        simulator.transition("start")
        samples = sum(len(simulator.step()) for _ in range(configuration.seconds))
        return {"samples": samples, "provenance": "synthetic"}
    raise ValueError("Unsupported job kind")


def run_once(database):
    with database.engine.begin() as conn:
        job = claim(conn, datetime.now(UTC))
    if job is None:
        return False
    try:
        with database.engine.connect() as conn:
            result = execute(conn, job)
        values = {"state": "succeeded", "result": result}
    except Exception:
        logger.warning("Job execution failed", extra={"job_kind": job["kind"]})
        values = {"state": "failed", "result": {"error": "Job execution failed"}}
        if job["attempts"] < 3:
            values.update(
                state="queued",
                available_at=datetime.now(UTC) + timedelta(seconds=2 ** job["attempts"]),
            )
    with database.engine.begin() as conn:
        conn.execute(
            update(jobs)
            .where(
                jobs.c.id == job["id"],
                jobs.c.state == "running",
                jobs.c.lease_until == job["lease_until"],
            )
            .values(lease_until=None, **values)
        )
    return True


if __name__ == "__main__":
    url = Settings().database_url
    if url is None:
        raise SystemExit("Set SEALGUARD_DATABASE_URL before starting the worker")
    database = Database(url.get_secret_value())
    try:
        while True:
            time.sleep(0.1 if run_once(database) else 2)
    except KeyboardInterrupt:
        pass
    finally:
        database.close()
