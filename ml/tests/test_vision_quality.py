from ml.vision.quality import inspect_images
from PIL import Image


def test_missing_and_duplicate(tmp_path):
    assert inspect_images(tmp_path)["status"] == "unavailable"
    for split in ("train", "test"):
        path = tmp_path / "metal_nut" / split / "good" / "000.png"
        path.parent.mkdir(parents=True)
        Image.new("RGB", (7, 5)).save(path)
    report = inspect_images(tmp_path)
    assert report["duplicate_files"] == 1
    assert report["status"] == "blocked"
