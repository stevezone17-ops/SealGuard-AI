import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import Settings
from app.main import create_app


def test_metrics_disabled_and_token_validation(tmp_path):
    with TestClient(create_app(Settings(environment="test", data_root=tmp_path))) as client:
        assert client.get("/metrics").status_code == 404
    with pytest.raises(ValidationError):
        Settings(metrics_token="short")


def test_metrics_authenticated_and_no_identifier_labels(tmp_path):
    token = "synthetic-test-metrics-token-32-characters"
    with TestClient(
        create_app(Settings(environment="test", data_root=tmp_path, metrics_token=token))
    ) as client:
        assert client.get("/metrics").status_code == 401
        assert client.get("/metrics", headers={"Authorization": "Bearer wrong"}).status_code == 401
        client.get("/not-a-real-path-private-identifier")
        response = client.get("/metrics", headers={"Authorization": "Bearer " + token})
        assert response.status_code == 200
        assert 'status_class="4xx"' in response.text
        assert "private-identifier" not in response.text
        assert token not in response.text
        assert response.headers["cache-control"] == "no-store"
        assert response.headers["x-content-type-options"] == "nosniff"
