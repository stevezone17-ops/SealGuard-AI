import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_recorded_thresholds_are_versioned_scoped_and_authorized(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(environment="test", data_root=tmp_path, database_url=url)
    with TestClient(create_app(settings)) as owner, TestClient(create_app(settings)) as viewer:
        emails = []
        for client in (owner, viewer):
            credentials = {
                "email": f"{uuid4().hex}@example.test",
                "password": "threshold-only test passphrase",
            }
            client.post("/api/v1/auth/register", json=credentials)
            assert client.post("/api/v1/auth/login", json=credentials).status_code == 200
            emails.append(credentials["email"])
        workspace = owner.post("/api/v1/workspaces", json={"name": "Thresholds"}).json()["id"]
        base = f"/api/v1/workspaces/{workspace}"
        invitation = owner.post(
            base + "/invitations", json={"email": emails[1], "role": "viewer"}
        ).json()
        viewer.post(base + "/join", json=invitation)
        asset = owner.post(
            base + "/assets",
            json={"name": "Synthetic threshold fixture", "external_id": "hydraulic-001"},
        ).json()["id"]
        sensor = owner.post(base + f"/assets/{asset}/sensors", json={"code": "pressure"}).json()[
            "id"
        ]
        route = base + f"/assets/{asset}/sensors/{sensor}/thresholds"
        payload = {
            "lower_bound": 90,
            "upper_bound": 145,
            "source_note": "Synthetic visualization reference",
        }
        assert viewer.post(route, json=payload).status_code == 403
        first = owner.post(route, json=payload)
        assert first.status_code == 201 and first.json()["unit"] == "bar"
        assert owner.post(route, json={**payload, "upper_bound": 80}).status_code == 422
        second = owner.post(route, json={**payload, "lower_bound": None, "upper_bound": None})
        assert second.status_code == 201
        history = viewer.get(route).json()["thresholds"]
        assert len(history) == 2 and history[0]["upper_bound"] is None
        assert history[1]["upper_bound"] == 145 and history[1]["actor_id"]
        assert owner.get(base + f"/assets/{uuid4()}/sensors/{sensor}/thresholds").status_code == 404
