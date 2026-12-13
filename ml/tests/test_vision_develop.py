import pytest
from PIL import Image

pytest.importorskip("torch")
from ml.vision.develop import develop  # noqa: E402


def test_bounded_fixture_run(tmp_path):
    directory = tmp_path / "raw/mvtec/metal_nut/train/good"
    directory.mkdir(parents=True)
    for i in range(5):
        Image.new("RGB", (16, 12), (i * 7, 1, 2)).save(directory / f"{i}.png")
    result = develop(tmp_path, "autoencoder", epochs=1)
    assert result["validation_records"] == 1
    assert result["bytes"] > 0
    assert len(result["artifact_sha256"]) == 64
