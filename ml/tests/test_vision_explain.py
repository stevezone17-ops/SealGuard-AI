import numpy as np
from ml.vision.explain import explain
from PIL import Image


def test_overlay_opacity():
    image = Image.new("RGB", (6, 4), "white")
    out = explain(image, np.zeros((4, 6)), 2, "absolute reconstruction error", 0)
    assert out["overlay"].tobytes() == image.tobytes()
    assert out["heatmap"].size == image.size
    assert out["scale_metadata"]["maximum"] == 2
    assert not out["scale_metadata"]["calibrated_probability"]


def test_numeric_scale_matches_actual_color_mapping():
    from matplotlib import colormaps

    field = np.array([[-1.0, 0.0, 1.0, 2.0, 4.0]])
    out = explain(Image.new("RGB", (5, 1)), field, 2.0, "fixture")
    pixels = np.array(out["heatmap"])
    expected = colormaps["inferno"](np.clip(field / 2, 0, 1), bytes=True)[..., :3]
    np.testing.assert_array_equal(pixels, expected)
    assert out["scale_metadata"]["data_minimum"] == -1
    assert out["scale_metadata"]["data_maximum"] == 4
    assert out["scale_metadata"]["colors"][-1]["hex"] == "#fcfea4"
    np.testing.assert_array_equal(
        np.array(out["legend"]),
        colormaps["inferno"](np.linspace(0, 1, 256)[None, :], bytes=True)[..., :3],
    )
