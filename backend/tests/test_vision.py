import io

import httpx
import pytest
from PIL import Image

from app.api import vision
from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_upload_validation(tmp_path, monkeypatch):
    app = create_app(Settings(environment="test", data_root=tmp_path))
    image = io.BytesIO()
    Image.new("RGB", (3, 2)).save(image, format="PNG")
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1/vision/"
    ) as client:
        assert (await client.get("models")).json() == {"models": []}
        assert not (await client.get("status")).json()["available"]
        assert (await client.get("models/unknown")).status_code == 404
        for data, code in [(image.getvalue(), 503), (b"abc", 415), (image.getvalue()[:20], 415)]:
            assert (await client.post("inspect", content=data)).status_code == code
        monkeypatch.setattr(vision, "PIXELS", 4)
        assert (await client.post("inspect", content=image.getvalue())).status_code == 413
        monkeypatch.setattr(vision, "LIMIT", 4)
        assert (await client.post("inspect", content=image.getvalue())).status_code == 413
        assert list(tmp_path.iterdir()) == []
