import pytest
from ml.datasets import visual
from PIL import Image


def test_official_split_preserved(tmp_path):
    category = tmp_path / "metal_nut"
    for relative, color in [("train/good/000.png", 0), ("test/scratch/000.png", 255)]:
        path = category / relative
        path.parent.mkdir(parents=True)
        Image.new("L", (8, 6), color).save(path)
    with pytest.raises(ValueError, match="mask"):
        visual.load(tmp_path)
    mask = category / "ground_truth/scratch/000_mask.png"
    mask.parent.mkdir(parents=True)
    Image.new("L", (8, 6), 255).save(mask)
    train, test = visual.load(tmp_path)
    assert (train.split, test.split, test.defect) == ("train", "test", "scratch")
    assert test.mask == mask
    mask.write_bytes(b"corrupted synthetic fixture")
    with pytest.raises(OSError):
        visual.load(tmp_path)
