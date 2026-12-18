import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_explanation_history_scope(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(
        environment="test", data_root=tmp_path, database_url=url, embedded_job_worker=False
    )
    with TestClient(create_app(settings)) as owner, TestClient(create_app(settings)) as other:
        for client in (owner, other):
            credentials = {
                "email": f"{uuid4().hex}@example.test",
                "password": "phase8-only long passphrase",
            }
            assert client.post("/api/v1/auth/register", json=credentials).status_code == 202
            assert client.post("/api/v1/auth/login", json=credentials).status_code == 200
        workspace = owner.post("/api/v1/workspaces", json={"name": "XAI scope"}).json()["id"]
        base = f"/api/v1/workspaces/{workspace}/explanations"
        assert owner.get(base).json() == {"items": []}
        assert owner.get(base + "/compatibility").json() == {"models": []}
        assert other.get(base).status_code == 404
        assert other.get(base + "/compatibility").status_code == 404
