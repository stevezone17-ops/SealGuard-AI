import tarfile

import pytest
from ml.vision.acquire import import_archive
from PIL import Image


def test_category_import(tmp_path):
    archive = tmp_path / "category.tar"
    with tarfile.open(archive, "w") as tar:
        for i, split in enumerate(("train", "test")):
            image = tmp_path / f"{split}.png"
            Image.new("RGB", (8, 8), (i, i, i)).save(image)
            tar.add(image, arcname=f"metal_nut/{split}/good/000.png")
    root = tmp_path / "data"
    with pytest.raises(ValueError, match="checksum"):
        import_archive(archive, root, "0" * 64)
    assert import_archive(archive, root)["records"] == 2
    with pytest.raises(FileExistsError):
        import_archive(archive, root)
