import pytest
from ml.datasets.visual import load
from PIL import Image

pytest.importorskip("torch")
from ml.vision.data import VisualDataset, loader, partitions  # noqa: E402


def test_partition_and_batch(tmp_path):
    for i, split in enumerate(("train", "train", "test")):
        path = tmp_path / "metal_nut" / split / "good" / f"{i}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (12, 8), (i, 1, 2)).save(path)
    samples = load(tmp_path)
    groups = partitions(samples)
    batch = next(iter(loader(VisualDataset(groups["validation"], "validation", 128))))
    assert batch["image"].shape == (1, 3, 128, 128)
    assert not batch["mask"].any()
    with pytest.raises(ValueError):
        VisualDataset(groups["test"], "train")[0]
