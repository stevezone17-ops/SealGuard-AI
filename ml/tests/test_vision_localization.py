import numpy as np
from ml.vision.localization import pixel_metrics, regions, restore


def test_coordinates_and_metrics():
    field = np.zeros((8, 8), np.float32)
    field[2:6, 4:] = 1
    mapped = restore(field, (8, 4), 8)
    mask, boxes = regions(mapped, 0.5)
    assert boxes == [{"x": 4, "y": 0, "width": 4, "height": 4, "pixels": 16}]
    assert set(pixel_metrics(mask, mapped, 0.5).values()) == {1}
