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


@pytest.mark.anyio
async def test_inference_with_local_synthetic_checkpoint(tmp_path, monkeypatch):
    pytest.importorskip("torch")
    monkeypatch.syspath_prepend(str(vision.ROOT))
    from ml.vision.develop import develop
    from ml.vision.evaluate import evaluate

    base = tmp_path / "raw/mvtec/metal_nut"
    for i, split in enumerate(["train/good"] * 5 + ["test/good", "test/scratch"]):
        path = base / split / f"{i}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (12, 16), (i * 10, 0, 0)).save(path)
    masks = base / "ground_truth/scratch"
    masks.mkdir(parents=True)
    Image.new("L", (12, 16), 255).save(masks / "6_mask.png")
    develop(tmp_path, "autoencoder", epochs=1)
    identifier = "autoencoder-128-1"
    evaluate(tmp_path, identifier)
    app = create_app(Settings(environment="test", data_root=tmp_path))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1/vision/"
    ) as client:
        payload = path.read_bytes()
        response = await client.post("inspect", params={"model": identifier}, content=payload)
        assert response.status_code == 200
        result = response.json()
        assert result["dimensions"] == [12, 16]
        assert result["heatmap"].startswith("data:image/png;base64,")
        assert result["mask"].startswith("data:image/png;base64,")
        assert result["heatmap_scale"]["colormap"] == "inferno"
        assert result["heatmap_scale"]["maximum"] > 0
        assert result["heatmap_scale"]["calibrated_probability"] is False
        assert len(result["heatmap_scale"]["colors"]) == 5
        assert result["heatmap_scale"]["legend_png"].startswith("data:image/png;base64,")
        (tmp_path / "models/vision" / identifier / "model.pt").write_bytes(b"modified")
        response = await client.post("inspect", params={"model": identifier}, content=payload)
        assert response.status_code == 503
