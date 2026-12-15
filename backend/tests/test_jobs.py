import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.core.database import Database
from app.core.schema import jobs, workspaces
from app.services.jobs import claim, run_once


def test_expired_lease_is_reclaimed_and_completed():
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    db = Database(url)
    try:
        with db.engine.begin() as conn:
            workspace = conn.scalar(
                workspaces.insert().values(name="Job test").returning(workspaces.c.id)
            )
            identifier = conn.scalar(
                jobs.insert()
                .values(
                    workspace_id=workspace,
                    kind="report",
                    state="running",
                    payload={},
                    idempotency_key=uuid4().hex,
                    attempts=1,
                    lease_until=datetime.now(UTC) - timedelta(seconds=90),
                )
                .returning(jobs.c.id)
            )
        assert run_once(db)
        with db.engine.begin() as conn:
            row = conn.execute(select(jobs).where(jobs.c.id == identifier)).mappings().one()
            assert row["state"] == "succeeded" and row["attempts"] == 2
            assert row["result"] == {"assets": 0, "telemetry": 0, "work_orders": 0}
            assert claim(conn, datetime.now(UTC)) is None
    finally:
        db.close()
