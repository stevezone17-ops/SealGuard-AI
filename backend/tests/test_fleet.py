import json
import os
import statistics
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select

from app.core.config import Settings
from app.core.schema import alerts, assets, runs, sensors, snapshots, telemetry, work_orders
from app.main import create_app


def test_server_fleet_pages_aggregates_and_isolation(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    with TestClient(
        create_app(Settings(environment="test", data_root=tmp_path, database_url=url))
    ) as client:
        credentials = {
            "email": f"{uuid4().hex}@example.test",
            "password": "synthetic-fleet test passphrase",
        }
        client.post("/api/v1/auth/register", json=credentials)
        client.post("/api/v1/auth/login", json=credentials)
        workspace = client.post("/api/v1/workspaces", json={"name": "Synthetic fleet"}).json()["id"]
        other = client.post("/api/v1/workspaces", json={"name": "Other"}).json()["id"]
        engine = create_engine(url)
        with engine.begin() as conn:
            identifiers = list(
                conn.scalars(
                    assets.insert().returning(assets.c.id),
                    [
                        {
                            "workspace_id": UUID(workspace),
                            "name": f"Synthetic fleet {i:03}",
                            "external_id": f"hydraulic-{i:03}",
                        }
                        for i in range(1, 126)
                    ],
                )
            )
            conn.execute(
                snapshots.insert(),
                [
                    {
                        "workspace_id": UUID(workspace),
                        "asset_id": asset,
                        "snapshot": {"state": "normal"},
                    }
                    for asset in identifiers[:60]
                ],
            )
            conn.execute(
                alerts.insert(),
                [
                    {
                        "workspace_id": UUID(workspace),
                        "asset_id": identifiers[i],
                        "rule": "synthetic_fixture",
                        "state": "open",
                        "evidence": {"provenance": "test fixture"},
                    }
                    for i in range(5)
                ],
            )
            conn.execute(
                work_orders.insert().values(
                    workspace_id=UUID(workspace),
                    asset_id=identifiers[0],
                    title="Synthetic maintenance fixture",
                    status="open",
                )
            )
            actual = conn.scalar(
                select(func.count())
                .select_from(assets)
                .where(assets.c.workspace_id == UUID(workspace))
            )
            sensor_ids = list(
                conn.scalars(
                    sensors.insert().returning(sensors.c.id),
                    [
                        {
                            "workspace_id": UUID(workspace),
                            "asset_id": identifier,
                            "code": "pressure",
                            "unit": "bar",
                        }
                        for identifier in identifiers[:3]
                    ],
                )
            )
            run = conn.scalar(
                runs.insert()
                .values(
                    workspace_id=UUID(workspace), external_id=uuid4().hex, provenance="synthetic"
                )
                .returning(runs.c.id)
            )
            conn.execute(
                telemetry.insert(),
                [
                    {
                        "workspace_id": UUID(workspace),
                        "asset_id": identifiers[i],
                        "sensor_id": sensor_ids[i],
                        "run_id": run,
                        "sequence": i,
                        "event_time": datetime.now(UTC) - timedelta(hours=i),
                        "unit": "bar",
                        "value": 120.0,
                        "quality": "observed",
                        "provenance": "synthetic",
                        "sample_hz": 1,
                    }
                    for i in range(2)
                ],
            )
        base = f"/api/v1/workspaces/{workspace}/fleet"
        first = client.get(base, params={"page_size": 20}).json()
        second = client.get(base, params={"page_size": 20, "page": 2}).json()
        assert first["total"] == actual == 125
        assert len(first["assets"]) == len(second["assets"]) == 20
        assert not set(row["id"] for row in first["assets"]) & set(
            row["id"] for row in second["assets"]
        )
        assert client.get(base, params={"q": "fleet 125"}).json()["total"] == 1
        assert client.get(base, params={"condition": "normal"}).json()["total"] == 60
        assert (
            client.get(base, params={"sort": "external_id", "direction": "desc"}).json()["assets"][
                0
            ]["external_id"]
            == "hydraulic-125"
        )
        assert client.get(base, params={"q": "%"}).json()["total"] == 0
        summary = client.get(base + "/summary").json()
        assert summary["assets"] == 125
        assert summary["conditions"] == {"normal": 60, "insufficient_data": 65}
        assert summary["alerts"] == {"open": 5}
        assert summary["maintenance"] == {"open": 1}
        assert summary["sensors"] == {"configured": 3, "recent": 1, "delayed": 1, "never_seen": 1}
        assert client.get(f"/api/v1/workspaces/{uuid4()}/fleet").status_code == 404
        assert client.get(f"/api/v1/workspaces/{other}/fleet/summary").json()["assets"] == 0
        assert client.get(base, params={"sort": "invalid"}).status_code == 422
        timings = {"page_ms": [], "summary_ms": []}
        for _ in range(10):
            timings["page_ms"].append(client.get(base).json()["query_ms"])
            timings["summary_ms"].append(client.get(base + "/summary").json()["query_ms"])
        result = {
            "assets": 125,
            "samples": 10,
            "conditions": (
                "Synthetic isolated workspace; same-machine PostgreSQL; "
                "API-reported elapsed including authorization and connection checkout."
            ),
            **{
                key: {
                    "median": statistics.median(values),
                    "p95": statistics.quantiles(values, n=100, method="inclusive")[94],
                }
                for key, values in timings.items()
            },
        }
        if destination := os.getenv("SEALGUARD_FLEET_BENCHMARK_PATH"):
            Path(destination).write_text(json.dumps(result, indent=2), encoding="utf-8")
        engine.dispose()
