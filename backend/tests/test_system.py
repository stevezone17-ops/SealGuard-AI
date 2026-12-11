from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_health() -> None:
    with TestClient(create_app(Settings(environment="test"))) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_status() -> None:
    with TestClient(create_app(Settings(environment="test"))) as client:
        response = client.get("/api/v1/status")
    assert response.status_code == 200
    assert response.json()["environment"] == "test"
    assert {module["state"] for module in response.json()["modules"]} == {
        "implemented",
        "planned",
    }
