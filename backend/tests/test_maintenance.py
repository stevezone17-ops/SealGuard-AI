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


def test_asset_choices_submit_workspace_id_not_display_name(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(environment="test", data_root=tmp_path, database_url=url)
    with TestClient(create_app(settings)) as client, TestClient(create_app(settings)) as outsider:
        for browser in (client, outsider):
            credentials = {
                "email": f"{uuid4().hex}@example.test",
                "password": "selection-only long passphrase",
            }
            assert browser.post("/api/v1/auth/register", json=credentials).status_code == 202
            assert browser.post("/api/v1/auth/login", json=credentials).status_code == 200
        first = client.post("/api/v1/workspaces", json={"name": "Asset choices"}).json()["id"]
        second = client.post("/api/v1/workspaces", json={"name": "Separate choices"}).json()["id"]
        base = f"/api/v1/workspaces/{first}"
        other = f"/api/v1/workspaces/{second}"
        asset = client.post(
            base + "/assets", json={"name": "Named pump", "external_id": "hydraulic-001"}
        ).json()
        foreign = client.post(
            other + "/assets", json={"name": "Other pump", "external_id": "hydraulic-002"}
        ).json()
        choices = client.get(base + "/fleet?q=hydraulic-001").json()["assets"]
        assert [(row["id"], row["name"], row["external_id"]) for row in choices] == [
            (asset["id"], "Named pump", "hydraulic-001")
        ]
        assert client.get(base + "/fleet?q=Other").json()["assets"] == []
        assert outsider.get(base + "/fleet").status_code in (403, 404)
        assert (
            client.post(
                base + "/work-orders", json={"title": "Review", "asset_id": asset["name"]}
            ).status_code
            == 422
        )
        assert (
            client.post(
                base + "/work-orders", json={"title": "Review", "asset_id": foreign["id"]}
            ).status_code
            == 404
        )
        assert outsider.post(
            base + "/work-orders", json={"title": "Review", "asset_id": asset["id"]}
        ).status_code in (403, 404)
        saved = client.post(
            base + "/work-orders", json={"title": "Review", "asset_id": choices[0]["id"]}
        )
        assert saved.status_code in (200, 201)
        assert saved.json()["asset_id"] == asset["id"]
