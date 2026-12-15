import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_work_order_survives_runtime_restart(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(environment="test", data_root=tmp_path, database_url=url)
    login = {
        "email": f"{uuid4().hex}@example.test",
        "password": "integration-only phase passphrase",
    }
    with TestClient(create_app(settings)) as client:
        assert client.post("/api/v1/auth/register", json=login).status_code == 202
        assert client.post("/api/v1/auth/login", json=login).status_code == 200
        workspace = client.post("/api/v1/workspaces", json={"name": "Orders"}).json()["id"]
        base = f"/api/v1/workspaces/{workspace}"
        asset = client.post(
            base + "/assets", json={"name": "Pump", "external_id": "hydraulic-001"}
        ).json()["id"]
        order = client.post(
            base + "/work-orders", json={"title": "Review pump", "asset_id": asset}
        ).json()["id"]
        route = f"{base}/work-orders/{order}"
        assert client.patch(route, json={"status": "closed"}).status_code == 409
        assert client.patch(route, json={"status": "in_progress"}).status_code == 200
    with TestClient(create_app(settings)) as client:
        assert client.post("/api/v1/auth/login", json=login).status_code == 200
        assert client.patch(route, json={"status": "closed"}).status_code == 200
        assert client.get(base + "/work-orders").json()["orders"][0]["status"] == "closed"
