import numpy as np
from matplotlib import colormaps
from PIL import Image


def explain(original, field, scale, method, alpha=0.45):
    if scale <= 0 or not np.isfinite(scale) or not 0 <= alpha <= 1:
        raise ValueError("Invalid display scale or opacity")
    if field.shape != (original.height, original.width) or not np.isfinite(field).all():
        raise ValueError("Expected finite original-coordinate field")
    normalized = np.clip(field / scale, 0, 1)
    heatmap = Image.fromarray(colormaps["inferno"](normalized, bytes=True)[..., :3])
    return {
        "heatmap": heatmap,
        "legend": Image.fromarray(
            colormaps["inferno"](np.linspace(0, 1, 256)[None, :], bytes=True)[..., :3]
        ),
        "overlay": Image.blend(original.convert("RGB"), heatmap, alpha),
        "method": method,
        "scale": [0, scale],
        "opacity": alpha,
        "scale_metadata": {
            "minimum": 0.0,
            "maximum": float(scale),
            "data_minimum": float(field.min()),
            "data_maximum": float(field.max()),
            "normalization": "clip(anomaly_score / display_maximum, 0, 1)",
            "colormap": "inferno",
            "calibrated_probability": False,
            "colors": [
                {
                    "position": position,
                    "hex": "#"
                    + "".join(
                        f"{channel:02x}"
                        for channel in colormaps["inferno"](position, bytes=True)[:3]
                    ),
                }
                for position in (0.0, 0.25, 0.5, 0.75, 1.0)
            ],
        },
    }
