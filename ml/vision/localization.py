import numpy as np
from PIL import Image
from scipy import ndimage
from sklearn.metrics import average_precision_score, roc_auc_score


class PixelHistogram:
    """Bounded-memory ranking over fixed score bins and exact mask overlap."""

    bins = 65536

    def __init__(self, threshold):
        self.threshold = threshold
        self.positive = np.zeros(self.bins, dtype=np.int64)
        self.negative = np.zeros_like(self.positive)
        self.tp = self.union = self.total = 0

    def add(self, truth, scores):
        if not np.isfinite(scores).all() or scores.min() < 0 or scores.max() > 2.00001:
            raise ValueError("Pixel scores outside the supported range")
        indices = np.minimum((scores * (self.bins / 2)).astype(np.int32), self.bins - 1)
        self.positive += np.bincount(indices[truth], minlength=self.bins)
        self.negative += np.bincount(indices[~truth], minlength=self.bins)
        predicted = scores > self.threshold
        self.tp += np.count_nonzero(truth & predicted)
        self.union += np.count_nonzero(truth | predicted)
        self.total += np.count_nonzero(truth) + np.count_nonzero(predicted)

    def metrics(self):
        tp = self.positive[::-1].cumsum()
        fp = self.negative[::-1].cumsum()
        recall = tp / tp[-1] if tp[-1] else None
        precision = tp / np.maximum(tp + fp, 1)
        return {
            "pixel_auroc": float(np.trapezoid(np.r_[0, recall], np.r_[0, fp / fp[-1]]))
            if recall is not None and fp[-1]
            else None,
            "pixel_ap": float(np.diff(recall, prepend=0) @ precision)
            if recall is not None
            else None,
            "pixel_histogram_bins": self.bins,
            "iou": self.tp / self.union if self.union else None,
            "dice": 2 * self.tp / self.total if self.total else None,
        }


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
