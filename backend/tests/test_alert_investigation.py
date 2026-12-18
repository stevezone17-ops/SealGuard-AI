import os
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from app.core.config import Settings
from app.core.schema import alerts
from app.main import create_app


def test_investigation_concurrency_authorization_and_restart(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(environment="test", data_root=tmp_path, database_url=url)
    identities = []
    with TestClient(create_app(settings)) as owner, TestClient(create_app(settings)) as outsider:
        for client in (owner, outsider):
            credentials = {
                "email": uuid4().hex + "@example.test",
                "password": "lifecycle-only long passphrase",
            }
            identities.append(credentials)
            assert client.post("/api/v1/auth/register", json=credentials).status_code == 202
            assert client.post("/api/v1/auth/login", json=credentials).status_code == 200
        workspace = owner.post("/api/v1/workspaces", json={"name": "Lifecycle fixture"}).json()[
            "id"
        ]
        base = f"/api/v1/workspaces/{workspace}"
        asset = owner.post(
            base + "/assets", json={"name": "Pump", "external_id": "hydraulic-001"}
        ).json()["id"]
        engine = create_engine(url)
        with engine.begin() as conn:
            identifier = conn.scalar(
                alerts.insert()
                .values(
                    workspace_id=UUID(workspace),
                    asset_id=UUID(asset),
                    rule="pressure",
                    state="open",
                    evidence={"value": 160},
                )
                .returning(alerts.c.id)
            )
        engine.dispose()
        route = base + f"/alerts/{identifier}/investigation"
        assert (
            outsider.post(route, json={"state": "investigating", "notes": "No access"}).status_code
            == 404
        )
        assert (
            owner.post(route, json={"state": "resolved", "notes": "Too early"}).status_code == 409
        )
        assert (
            owner.post(
                route, json={"state": "investigating", "notes": "Review sensor context"}
            ).status_code
            == 200
        )
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(
                pool.map(
                    lambda _: (
                        owner.post(
                            route,
                            json={
                                "state": "resolved",
                                "notes": "Reviewed recorded evidence; no safety conclusion",
                            },
                        ).status_code
                    ),
                    range(2),
                )
            )
        assert sorted(results) == [200, 409]
        events = owner.get(base + f"/alerts/{identifier}/events").json()["events"]
        assert len(events) == 2
    with TestClient(create_app(settings)) as restored:
        restored.post("/api/v1/auth/login", json=identities[0])
        assert len(restored.get(base + f"/alerts/{identifier}/events").json()["events"]) == 2
