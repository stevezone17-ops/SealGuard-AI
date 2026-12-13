import numpy as np
from PIL import Image
from scipy import ndimage
from sklearn.metrics import average_precision_score, roc_auc_score


def restore(scores, size, resolution, sigma=0):
    width, height = size
    field = Image.fromarray(np.asarray(scores, dtype=np.float32))
    field = field.resize((resolution, resolution), Image.Resampling.BILINEAR)
    scale = resolution / max(size)
    w, h = max(1, round(width * scale)), max(1, round(height * scale))
    left, top = round((resolution - w) / 2), round((resolution - h) / 2)
    field = field.crop((left, top, left + w, top + h))
    values = np.asarray(field.resize(size, Image.Resampling.BILINEAR))
    return ndimage.gaussian_filter(values, sigma) if sigma else values


def regions(field, threshold):
    mask = field > threshold
    labels, _ = ndimage.label(mask)
    boxes = []
    for index, (y, x) in enumerate(ndimage.find_objects(labels), start=1):
        boxes.append(
            {
                "x": x.start,
                "y": y.start,
                "width": x.stop - x.start,
                "height": y.stop - y.start,
                "pixels": int((labels[y, x] == index).sum()),
            }
        )
    return mask, boxes


def pixel_metrics(truth, scores, threshold):
    truth = np.asarray(truth, dtype=bool).ravel()
    scores = np.asarray(scores).ravel()
    mask = scores > threshold
    tp = int((truth & mask).sum())
    union = int((truth | mask).sum())
    return {
        "pixel_auroc": roc_auc_score(truth, scores) if len(np.unique(truth)) == 2 else None,
        "pixel_ap": average_precision_score(truth, scores) if truth.any() else None,
        "iou": tp / union if union else None,
        "dice": 2 * tp / (int(truth.sum()) + int(mask.sum())) if union else None,
    }
