from collections.abc import AsyncIterator

import httpx
import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.main import create_app
from app.schemas.system import ErrorResponse, Health, SystemStatus


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
async def client() -> AsyncIterator[httpx.AsyncClient]:
    app = create_app(Settings(environment="test", cors_origins=["http://localhost:3000"]))

    @app.get("/test/validation")
    async def validation(count: int) -> int:
        return count

    @app.get("/test/failure")
    async def failure() -> None:
        raise RuntimeError("private diagnostic")

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as test_client:
        yield test_client


@pytest.mark.anyio
async def test_health(client: httpx.AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200
    assert Health.model_validate(response.json()).status == "ok"
    assert response.headers["x-request-id"]


@pytest.mark.anyio
async def test_status(client: httpx.AsyncClient) -> None:
    response = await client.get("/api/v1/status")
    assert response.status_code == 200
    status = SystemStatus.model_validate(response.json())
    assert status.environment == "test"
    assert {module.state for module in status.modules} == {"implemented", "planned"}


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("method", "path", "status", "code"),
    [
        ("GET", "/unknown", 404, "http_404"),
        ("POST", "/health", 405, "http_405"),
        ("GET", "/test/validation?count=x", 422, "invalid_request"),
        ("GET", "/test/failure", 500, "internal_error"),
    ],
)
async def test_error_contract(
    client: httpx.AsyncClient, method: str, path: str, status: int, code: str
) -> None:
    response = await client.request(method, path)
    assert response.status_code == status
    error = ErrorResponse.model_validate(response.json())
    assert error.code == code
    assert error.request_id == response.headers["x-request-id"]
    assert "private diagnostic" not in response.text


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("origin", "allowed"), [("http://localhost:3000", True), ("https://untrusted.example", False)]
)
async def test_cors(client: httpx.AsyncClient, origin: str, allowed: bool) -> None:
    response = await client.options(
        "/health", headers={"Origin": origin, "Access-Control-Request-Method": "GET"}
    )
    assert response.status_code == (200 if allowed else 400)
    assert ("access-control-allow-origin" in response.headers) is allowed


def test_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SEALGUARD_ENVIRONMENT", "production")
    assert Settings().environment == "production"
    with pytest.raises(ValidationError):
        Settings(cors_origins=["*"])
    monkeypatch.setenv("SEALGUARD_ENVIRONMENT", "unexpected")
    with pytest.raises(ValidationError):
        Settings()
