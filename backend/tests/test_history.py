import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api import history
from app.core.config import Settings
from app.main import create_app


def test_workspace_prediction_history(tmp_path, monkeypatch):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    monkeypatch.setattr(history, "predict", lambda *_: {"model_id": "ai4i", "version": "fixture"})
    monkeypatch.setattr(history, "registry", lambda _: {"ai4i": {"artifact_sha256": "0" * 64}})
    app = create_app(Settings(environment="test", data_root=tmp_path, database_url=url))
    with TestClient(app) as client:
        credentials = {"email": f"{uuid4().hex}@example.test", "password": "valid long passphrase"}
        client.post("/api/v1/auth/register", json=credentials)
        assert client.post("/api/v1/auth/login", json=credentials).status_code == 200
        base = "/api/v1/workspaces"
        workspace = client.post(base, json={"name": "Test"}).json()["id"]
        other = client.post(base, json={"name": "Other"}).json()["id"]
        payload = {
            "product_type": "L",
            "air_temperature_k": 300.0,
            "process_temperature_k": 310.0,
            "rotational_speed_rpm": 1500,
            "torque_nm": 40.0,
            "tool_wear_min": 10,
        }
        assert client.post("/api/v1/predictions/ai4i", json=payload).status_code == 404
        result = client.post(f"{base}/{workspace}/predict/ai4i", json=payload)
        assert result.status_code == 200
        path = "/history/predictions/" + result.json()["history_id"]
        assert client.get(f"{base}/{workspace}{path}").status_code == 200
        assert client.get(f"{base}/{other}{path}").status_code == 404
