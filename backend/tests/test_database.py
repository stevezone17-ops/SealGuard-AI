import os

import pytest
from fastapi.testclient import TestClient

from app.api.database import expected_revision
from app.core.config import Settings
from app.main import create_app


def test_sqlite_mode_readiness(tmp_path):
    settings = Settings(environment="test", data_root=tmp_path, database_url=None)
    with TestClient(create_app(settings)) as client:
        assert client.get("/ready").json() == {"ready": True, "mode": "sqlite_research"}


def test_actual_postgres_readiness(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires a local PostgreSQL instance")
    settings = Settings(environment="test", data_root=tmp_path, database_url=url)
    with TestClient(create_app(settings)) as client:
        response = client.get("/ready")
        assert response.status_code == 200
        assert response.json() == {"ready": True, "mode": "postgresql"}


def test_readiness_requires_current_migration_head():
    from pathlib import Path

    from alembic.script import ScriptDirectory

    assert (
        expected_revision()
        == ScriptDirectory(
            str(Path(__file__).resolve().parents[1] / "migrations")
        ).get_current_head()
    )
