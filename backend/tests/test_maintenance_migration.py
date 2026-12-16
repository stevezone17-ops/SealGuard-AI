import os
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


def test_legacy_work_order_survives_additive_upgrade(monkeypatch):
    raw = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not raw:
        pytest.skip("Requires PostgreSQL create-database permission for isolated rehearsal")
    name = "sealguard_p7_migration_" + uuid4().hex[:12]
    assert name.startswith("sealguard_p7_migration_") and name.replace("_", "").isalnum()
    url = make_url(raw)
    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f'CREATE DATABASE "{name}"'))
    target = url.set(database=name)
    monkeypatch.setenv("SEALGUARD_DATABASE_URL", target.render_as_string(hide_password=False))
    root = Path(__file__).resolve().parents[1]
    config = Config(str(root / "alembic.ini"))
    config.set_main_option("script_location", str(root / "migrations"))
    engine = None
    try:
        command.upgrade(config, "p7_fleet_indexes")
        engine = create_engine(target)
        workspace, asset, order = uuid4(), uuid4(), uuid4()
        with engine.begin() as conn:
            conn.execute(
                text("INSERT INTO workspaces (id,name) VALUES (:id,'Legacy rehearsal')"),
                {"id": workspace},
            )
            conn.execute(
                text(
                    "INSERT INTO assets (id,workspace_id,name,external_id) "
                    "VALUES (:id,:workspace,'Legacy pump','hydraulic-001')"
                ),
                {"id": asset, "workspace": workspace},
            )
            conn.execute(
                text(
                    "INSERT INTO work_orders (id,workspace_id,asset_id,title,status) "
                    "VALUES (:id,:workspace,:asset,'Preserved record','in_progress')"
                ),
                {"id": order, "workspace": workspace, "asset": asset},
            )
        command.upgrade(config, "head")
        command.check(config)
        with engine.connect() as conn:
            row = (
                conn.execute(text("SELECT * FROM work_orders WHERE id=:id"), {"id": order})
                .mappings()
                .one()
            )
            assert row["title"] == "Preserved record" and row["status"] == "in_progress"
            assert row["priority"] == "normal" and row["assignee_id"] is None
            assert row["notes"] == "" and row["completed_at"] is None
    finally:
        if engine is not None:
            engine.dispose()
        # Only this test-created database is removed; existing databases are never targeted.
        with admin.connect() as conn:
            conn.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
        admin.dispose()
