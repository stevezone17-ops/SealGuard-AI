import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_queued_cancellation_and_actor_authorization(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    # Deliberately hold this queue in queued state; worker execution has separate tests.
    settings = Settings(
        environment="test", data_root=tmp_path, database_url=url, embedded_job_worker=False
    )
    with TestClient(create_app(settings)) as owner, TestClient(create_app(settings)) as other:
        emails = []
        for client in (owner, other):
            credentials = {
                "email": f"{uuid4().hex}@example.test",
                "password": "cancel-only test passphrase",
            }
            client.post("/api/v1/auth/register", json=credentials)
            client.post("/api/v1/auth/login", json=credentials)
            emails.append(credentials["email"])
        workspace = owner.post("/api/v1/workspaces", json={"name": "Cancellation"}).json()["id"]
        base = f"/api/v1/workspaces/{workspace}"
        invitation = owner.post(
            base + "/invitations", json={"email": emails[1], "role": "engineer"}
        ).json()
        other.post(base + "/join", json=invitation)
        queued = owner.post(base + "/jobs", json={"kind": "report", "idempotency_key": uuid4().hex})
        assert queued.status_code == 202 and queued.json()["state"] == "queued"
        route = base + "/jobs/" + queued.json()["id"] + "/cancel"
        assert other.post(route).status_code == 404
        assert owner.post(route).status_code == 200
        assert owner.get(base + "/jobs").json()["jobs"][0]["state"] == "cancelled"
        assert owner.post(route).status_code == 404
