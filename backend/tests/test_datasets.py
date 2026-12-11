import json
from pathlib import Path

import httpx
import pytest

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.anyio
async def test_readiness_uses_manifest_and_filters_private_fields(tmp_path: Path) -> None:
    reports = tmp_path / "reports"
    reports.mkdir()
    (reports / "ai4i.json").write_text(
        json.dumps(
            {
                "id": "ai4i",
                "version": "uci-601",
                "records": 7,
                "acquisition": "acquired",
                "validation": "passed",
                "processing": "complete",
                "path": str(tmp_path),
            }
        )
    )
    (reports / "hydraulic.json").write_text("{invalid")
    app = create_app(Settings(environment="test", data_root=tmp_path))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/api/v1/datasets/status")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    records = {item["id"]: item for item in response.json()}
    assert records["ai4i"]["readiness"] == "ready"
    assert records["ai4i"]["records"] == 7
    assert "path" not in records["ai4i"]
    for identifier in ("hydraulic", "mvtec", "oring"):
        assert records[identifier]["readiness"] == "unavailable"
        assert records[identifier]["records"] is None
