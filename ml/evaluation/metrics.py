"""Multiclass metrics with explicitly undefined binary ranking scores."""

import numpy as np
from sklearn import metrics


def evaluate(
    truth: np.ndarray,
    predicted: np.ndarray,
    *,
    classes: list[int],
    scores: np.ndarray | None = None,
) -> dict:
    truth = np.asarray(truth)
    predicted = np.asarray(predicted)
    precision, recall, f1, support = metrics.precision_recall_fscore_support(
        truth,
        predicted,
        labels=classes,
        zero_division=np.nan,
    )
    observed = support > 0
    class_report = {}
    for index, label in enumerate(classes):
        class_report[str(label)] = {
            "precision": float(precision[index]) if np.isfinite(precision[index]) else None,
            "recall": float(recall[index]) if np.isfinite(recall[index]) else None,
            "f1": float(f1[index]) if np.isfinite(f1[index]) else None,
            "support": int(support[index]),
        }
    valid_ranking = scores is not None and len(classes) == 2 and np.unique(truth).size == 2
    positive = truth == classes[-1]
    return {
        "accuracy": float(metrics.accuracy_score(truth, predicted)),
        "balanced_accuracy": float(np.mean(recall[observed])),
        "macro_f1": float(f1[observed].mean()),
        "weighted_f1": float(np.average(f1[observed], weights=support[observed])),
        "mcc": float(metrics.matthews_corrcoef(truth, predicted)),
        "classes": classes,
        "class_report": class_report,
        "confusion_matrix": metrics.confusion_matrix(truth, predicted, labels=classes).tolist(),
        "roc_auc": float(metrics.roc_auc_score(positive, scores)) if valid_ranking else None,
        "average_precision": (
            float(metrics.average_precision_score(positive, scores)) if valid_ranking else None
        ),
    }
