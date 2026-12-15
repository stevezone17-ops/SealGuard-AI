import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_workspace_invitation_and_tenant_isolation(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(environment="test", data_root=tmp_path, database_url=url)
    with TestClient(create_app(settings)) as owner, TestClient(create_app(settings)) as viewer:
        for client in (owner, viewer):
            credentials = {
                "email": f"{uuid4().hex}@example.test",
                "password": "super long passphrase",
            }
            assert client.post("/api/v1/auth/register", json=credentials).status_code == 202
            assert client.post("/api/v1/auth/login", json=credentials).status_code == 200
        route = "/api/v1/workspaces"
        workspace = owner.post(route, json={"name": "Research"}).json()["id"]
        scoped = f"{route}/{workspace}"
        assert viewer.get(scoped).status_code == 404
        invitation = owner.post(
            scoped + "/invitations", json={"email": credentials["email"], "role": "viewer"}
        ).json()
        assert viewer.post(scoped + "/join", json={"token": "0" * 43}).status_code == 404
        assert viewer.post(scoped + "/join", json=invitation).status_code == 200
        assert viewer.post(scoped + "/join", json=invitation).status_code == 404
        assert viewer.get(scoped).json()["role"] == "viewer"
        assert viewer.patch(scoped, json={"name": "Forbidden"}).status_code == 403
