"""End-to-end pipeline coverage using generated synthetic image fixtures."""

import numpy as np
from ml.datasets import split, visual
from ml.validation import quality
from PIL import Image


def test_visual_pipeline_keeps_batches_in_separate_partitions(tmp_path, monkeypatch):
    monkeypatch.setenv("SEALGUARD_DATA_ROOT", str(tmp_path))
    category = tmp_path / "raw" / "mvtec" / "metal_nut"
    inputs = {
        "train/good/000.png": 30,
        "train/good/001.png": 60,
        "test/scratch/000.png": 90,
        "ground_truth/scratch/000_mask.png": 255,
    }
    for relative, color in inputs.items():
        path = category / relative
        path.parent.mkdir(exist_ok=True, parents=True)
        Image.new("L", (12, 8), color).save(path)
    manifest = visual.import_local()
    assert manifest["records"] == 3
    assert quality.run("mvtec")["status"] == "passed"
    result = split.run("mvtec")
    assert result["counts"] == {"train": 1, "validation": 1, "test": 1}
    output = tmp_path / "processed" / "mvtec"
    with np.load(output / "test" / "batch-0000.npz") as batch:
        assert batch["ids"].tolist() == ["metal_nut/test/scratch/000.png"]
        assert batch["images"].shape == (1, 3, 384, 384)
        assert set(np.unique(batch["mask_0"])) == {0, 255}
    Image.new("L", (12, 8), 0).save(category / "ground_truth/scratch/000_mask.png")
    assert quality.run("mvtec", strict=False)["status"] == "failed"
