import numpy as np
from ml.vision.localization import PixelHistogram, pixel_metrics, regions, restore


def test_coordinates_and_metrics():
    field = np.zeros((8, 8), np.float32)
    field[2:6, 4:] = 1
    mapped = restore(field, (8, 4), 8)
    mask, boxes = regions(mapped, 0.5)
    assert boxes == [{"x": 4, "y": 0, "width": 4, "height": 4, "pixels": 16}]
    assert set(pixel_metrics(mask, mapped, 0.5).values()) == {1}


def test_histogram_matches_exact_metrics_on_separated_scores():
    truth = np.array([[False, True, False, True]])
    scores = np.array([[0.3, 0.9, 0.8, 0.6]])
    histogram = PixelHistogram(0.7)
    histogram.add(truth[:, :2], scores[:, :2])
    histogram.add(truth[:, 2:], scores[:, 2:])
    approximate = histogram.metrics()
    for name, value in pixel_metrics(truth, scores, 0.7).items():
        assert np.isclose(approximate[name], value)
