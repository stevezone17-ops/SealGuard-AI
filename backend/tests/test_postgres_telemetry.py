import os
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import func, select

from app.core.database import Database
from app.core.schema import alert_events, alerts, snapshots, telemetry, workspaces
from app.schemas.telemetry import ReceivedTelemetry
from app.services.import_sqlite import import_telemetry
from app.services.postgres_telemetry import PostgresTelemetry
from app.services.simulator import SimulationConfig, Simulator
from app.services.telemetry_store import TelemetryStore


def test_readonly_sqlite_import_deduplicates(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    db = Database(url)
    workspace = uuid4()
    with db.engine.begin() as conn:
        conn.execute(workspaces.insert().values(id=workspace, name="Migration fixture"))
    sim = Simulator(SimulationConfig(), "benchmark", datetime.now(UTC))
    sim.transition("start")
    records = [ReceivedTelemetry(event=event) for event in sim.step()]
    path = tmp_path / "phase5.sqlite3"
    TelemetryStore(path).write(records)
    original = path.read_bytes()
    target = PostgresTelemetry(db, workspace)
    try:
        assert import_telemetry(path, target) == (9, 9)
        assert import_telemetry(path, target) == (9, 0)
        incident = {
            "id": uuid4().hex,
            "asset_id": "hydraulic-001",
            "rule": "pressure",
            "event_time": datetime.now(UTC),
            "resolved_at": None,
        }
        target.persist_monitor({"hydraulic-001": {"state": "normal"}}, [incident])
        incident["resolved_at"] = datetime.now(UTC)
        target.persist_monitor({}, [incident])
        target.persist_monitor({}, [incident])
        with db.engine.connect() as conn:
            assert (
                conn.scalar(
                    select(func.count())
                    .select_from(telemetry)
                    .where(telemetry.c.workspace_id == workspace)
                )
                == 9
            )
            assert (
                conn.scalar(select(alerts.c.state).where(alerts.c.workspace_id == workspace))
                == "resolved"
            )
            assert (
                conn.scalar(
                    select(func.count())
                    .select_from(alert_events)
                    .where(alert_events.c.workspace_id == workspace)
                )
                == 2
            )
            assert conn.scalar(
                select(snapshots.c.snapshot).where(snapshots.c.workspace_id == workspace)
            ) == {"state": "normal"}
        assert path.read_bytes() == original
    finally:
        db.close()
