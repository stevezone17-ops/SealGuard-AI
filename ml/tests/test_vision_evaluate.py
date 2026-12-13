import pytest
from PIL import Image

pytest.importorskip("torch")
from ml.vision.develop import develop  # noqa: E402
from ml.vision.evaluate import directory, evaluate, load_frozen  # noqa: E402


def test_frozen_fixture_evaluation(tmp_path):
    home = tmp_path / "raw/mvtec/metal_nut"
    for index, split in enumerate(["train/good"] * 5 + ["test/good", "test/scratch"]):
        path = home / split / f"{index}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (16, 16), (index * 20, 0, 0)).save(path)
    masks = home / "ground_truth/scratch"
    masks.mkdir(parents=True)
    Image.new("L", (16, 16), 255).save(masks / "6_mask.png")
    develop(tmp_path, "autoencoder", epochs=1)
    identifier = "autoencoder-128-1"
    result = evaluate(tmp_path, identifier)
    assert result["records"] == 2
    assert "pixel_ap" in result
    path = directory(tmp_path, identifier)
    (path / "model.pt").write_bytes(b"modified")
    with pytest.raises(ValueError, match="integrity"):
        load_frozen(path)
