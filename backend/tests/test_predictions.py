from pathlib import Path

import httpx
import pytest

from app.core.config import Settings
from app.main import create_app

MEASUREMENTS = {
    "product_type": "L",
    "air_temperature_k": 300.0,
    "process_temperature_k": 310.0,
    "rotational_speed_rpm": 1500,
    "torque_nm": 40.0,
    "tool_wear_min": 30,
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_predictions_validate_inputs_and_missing_artifacts(tmp_path: Path):
    app = create_app(Settings(environment="test", data_root=tmp_path))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/api/v1/models")
        assert all(item["status"] == "unavailable" for item in response.json())
        assert (await client.get("/api/v1/models/unknown")).status_code == 404
        endpoint = "/api/v1/predictions/ai4i"
        assert (await client.post(endpoint, json=MEASUREMENTS)).status_code == 503
        forbidden = await client.post(endpoint, json={**MEASUREMENTS, "path": "local"})
        assert forbidden.status_code == 422
        mistyped = await client.post(endpoint, json={**MEASUREMENTS, "torque_nm": "40"})
        assert mistyped.status_code == 422
        assert (await client.post(endpoint, json={"product_type": "L"})).status_code == 422
