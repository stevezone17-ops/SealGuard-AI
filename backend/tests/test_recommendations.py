import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_review_and_idempotent_order_and_isolation(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(
        environment="test", data_root=tmp_path, database_url=url, embedded_job_worker=False
    )
    with TestClient(create_app(settings)) as owner, TestClient(create_app(settings)) as other:
        for client in (owner, other):
            credentials = {
                "email": uuid4().hex + "@example.test",
                "password": "phase8-only long passphrase",
            }
            assert client.post("/api/v1/auth/register", json=credentials).status_code == 202
            assert client.post("/api/v1/auth/login", json=credentials).status_code == 200
        workspace = owner.post("/api/v1/workspaces", json={"name": "Recommendation test"}).json()[
            "id"
        ]
        base = f"/api/v1/workspaces/{workspace}"
        asset = owner.post(
            base + "/assets", json={"name": "Pump", "external_id": "hydraulic-001"}
        ).json()["id"]
        diagnostic = owner.post(base + f"/assets/{asset}/diagnostics").json()["id"]
        source = base + "/recommendations/from-diagnostic/" + diagnostic
        first = owner.post(source)
        assert first.status_code == 200
        identifier = first.json()["id"]
        assert owner.post(source).json()["id"] == identifier
        route = base + "/recommendations/" + identifier
        assert other.get(route).status_code == 404
        assert (
            other.post(
                route + "/review", json={"decision": "accepted", "notes": "No access"}
            ).status_code
            == 404
        )
        assert owner.post(route + "/work-order").status_code == 409
        assert (
            owner.post(
                route + "/review", json={"decision": "deferred", "notes": "Need observations"}
            ).status_code
            == 200
        )
        assert (
            owner.post(
                route + "/review",
                json={"decision": "accepted", "notes": "Review data availability only"},
            ).status_code
            == 200
        )
        order = owner.post(route + "/work-order").json()["id"]
        assert owner.post(route + "/work-order").json()["id"] == order
        assert owner.get(route).json()["work_order_id"] == order
        assert len(owner.get(route).json()["events"]) == 3
        inbox = owner.get(base + "/recommendations/notifications/inbox").json()["items"]
        assert len(inbox) == 1 and inbox[0]["read"] is False
        notification = base + "/recommendations/notifications/" + inbox[0]["id"] + "/read"
        assert other.post(notification).status_code == 404
        assert owner.post(notification).json() == {"read": True}
        assert (
            owner.get(base + "/recommendations/notifications/inbox").json()["items"][0]["read"]
            is True
        )
