import os
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from app.core.config import Settings
from app.core.schema import components, runs, snapshots, telemetry
from app.main import create_app


def test_asset_detail_uses_scoped_persistent_records(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(environment="test", data_root=tmp_path, database_url=url)
    with TestClient(create_app(settings)) as client:
        login = {"email": f"{uuid4().hex}@example.test", "password": "detail-only test passphrase"}
        client.post("/api/v1/auth/register", json=login)
        assert client.post("/api/v1/auth/login", json=login).status_code == 200
        workspace = client.post("/api/v1/workspaces", json={"name": "Detail"}).json()["id"]
        other = client.post("/api/v1/workspaces", json={"name": "Other"}).json()["id"]
        base = f"/api/v1/workspaces/{workspace}"
        asset = client.post(
            base + "/assets", json={"name": "Pump", "external_id": "hydraulic-001"}
        ).json()["id"]
        route = base + "/assets/" + asset
        sensor = client.post(route + "/sensors", json={"code": "pressure"}).json()["id"]
        engine = create_engine(url)
        with engine.begin() as conn:
            scope = {"workspace_id": UUID(workspace), "asset_id": UUID(asset)}
            conn.execute(components.insert().values(**scope, name="Pump"))
            conn.execute(
                snapshots.insert().values(**scope, snapshot={"state": "insufficient_data"})
            )
            run = conn.scalar(
                runs.insert()
                .values(
                    workspace_id=UUID(workspace), external_id=uuid4().hex, provenance="synthetic"
                )
                .returning(runs.c.id)
            )
            conn.execute(
                telemetry.insert().values(
                    **scope,
                    sensor_id=UUID(sensor),
                    run_id=run,
                    sequence=0,
                    event_time=datetime.now(UTC),
                    unit="bar",
                    quality="observed",
                    provenance="synthetic",
                    value=120.0,
                    sample_hz=1,
                )
            )
        engine.dispose()
        client.post(base + "/work-orders", json={"asset_id": asset, "title": "Recorded task"})
        result = client.get(route + "/overview").json()
        assert result["components"][0]["name"] == "Pump"
        assert result["readings"][0]["value"] == 120.0
        assert result["orders"][0]["title"] == "Recorded task"
        assert result["snapshots"][0]["snapshot"]["state"] == "insufficient_data"
        assert result["predictions"] == []
        assert client.get(f"/api/v1/workspaces/{other}/assets/{asset}/overview").status_code == 404
