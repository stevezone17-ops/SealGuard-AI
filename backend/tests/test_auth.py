import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_postgres_session_rotation_and_revocation(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    app = create_app(Settings(environment="test", data_root=tmp_path, database_url=url))
    credentials = {"email": f"{uuid4().hex}@example.test", "password": "long unique passphrase"}
    with TestClient(app) as client:
        prefix = "/api/v1/auth"
        assert client.post(prefix + "/register", json=credentials).status_code == 202
        assert client.post(prefix + "/register", json=credentials).status_code == 202
        login = client.post(prefix + "/login", json=credentials)
        assert login.status_code == 200
        assert "HttpOnly" in login.headers["set-cookie"]
        assert client.get(prefix + "/me").json()["email"] == credentials["email"]
        assert (
            client.patch(
                prefix + "/me",
                json={"display_name": "Analyst"},
                headers={"Origin": "https://external.example"},
            ).status_code
            == 403
        )
        request = {
            "current_password": credentials["password"],
            "new_password": "another passphrase",
        }
        assert client.post(prefix + "/change-password", json=request).status_code == 200
        assert client.get(prefix + "/me").status_code == 401
        assert client.post(prefix + "/login", json=credentials).status_code == 401
        credentials["password"] = request["new_password"]
        assert client.post(prefix + "/login", json=credentials).status_code == 200
        assert client.post(prefix + "/logout").status_code == 200
        assert client.get(prefix + "/me").status_code == 401
