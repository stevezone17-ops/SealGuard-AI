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
        "overlay": Image.blend(original.convert("RGB"), heatmap, alpha),
        "method": method,
        "scale": [0, scale],
        "opacity": alpha,
    }
