import numpy as np
from ml.vision.explain import explain
from PIL import Image


def test_overlay_opacity():
    image = Image.new("RGB", (6, 4), "white")
    out = explain(image, np.zeros((4, 6)), 2, "absolute reconstruction error", 0)
    assert out["overlay"].tobytes() == image.tobytes()
    assert out["heatmap"].size == image.size
