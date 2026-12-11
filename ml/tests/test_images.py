import numpy as np
import pytest
from ml.datasets.visual import Sample
from ml.preprocessing.images import ImageConfig, prepare
from PIL import Image


def test_mask_geometry_and_holdout_determinism(tmp_path):
    pixels = np.zeros((12, 10), dtype=np.uint8)
    pixels[3:9, 3:8] = 255
    image = tmp_path / "image.png"
    mask = tmp_path / "mask.png"
    Image.fromarray(pixels).save(image)
    Image.fromarray(pixels).save(mask)
    sample = Sample("id", "fixture", "train", "fixture", image, mask, (10, 12), 1, "test")
    config = ImageConfig(size=(10, 12), rotation=12, horizontal_flip=True)
    x, y = prepare(sample, "train", config, seed=7)
    repeated, repeated_mask = prepare(sample, "train", config, seed=7)
    assert np.array_equal(x, repeated)
    assert np.array_equal(y, repeated_mask)
    assert x.shape == (3, 12, 10)
    assert x.min() >= 0 and x.max() <= 1
    assert set(np.unique(y)) == {0, 255}
    assert np.mean((x[0] > 0.5) == (y > 0)) > 0.95
    first, _ = prepare(sample, "validation", config, seed=7)
    second, _ = prepare(sample, "validation", config, seed=11)
    assert np.array_equal(first, second)
    image.write_bytes(b"invalid")
    with pytest.raises(OSError):
        prepare(sample, "validation", config)
