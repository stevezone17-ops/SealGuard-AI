"""Sigmoid calibration from chronological out-of-fold training predictions."""

import json

import numpy as np
from ml.datasets.registry import data_root, write_json
from ml.experiments.inputs import read_partition
from ml.training.anomaly import select_threshold
from ml.training.classifiers import fit
from ml.training.selection import folds
from scipy.special import expit, logit
from sklearn.calibration import calibration_curve
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, confusion_matrix, log_loss

TARGET = "Machine failure"


def score(calibration: dict, probabilities: np.ndarray) -> np.ndarray:
    return expit(
        calibration["intercept"]
        + calibration["slope"] * logit(np.clip(probabilities, 1e-6, 1 - 1e-6))
    )


def category(probability: float, policy: dict, *, in_range: bool = True) -> str:
    if not in_range:
        return "Insufficient evidence"
    if probability >= policy["high"]:
        return "High risk"
    if probability >= policy["elevated"]:
        return "Elevated risk"
    return "Normal"


def run() -> dict:
    root = data_root()
    selected = json.loads((root / "reports" / "ai4i-selection.json").read_text())[0]["selected"]
    train, labels = read_partition("ai4i", TARGET, "train")
    valid, actual = read_partition("ai4i", TARGET, "validation")
    family, params = selected["family"], selected["parameters"]
    samples, targets = [], []
    for left, right in folds(train, labels):
        fitted = fit("ai4i", family, train.iloc[left], labels.iloc[left], parameters=params)
        samples.extend(fitted.predict_proba(train.iloc[right])[:, 1])
        targets.extend(labels.iloc[right])
    logits = logit(np.clip(samples, 1e-6, 1 - 1e-6)).reshape(-1, 1)
    calibration = LogisticRegression().fit(logits, targets)
    policy = {
        "slope": float(calibration.coef_[0, 0]),
        "intercept": float(calibration.intercept_[0]),
        "fit_records": len(targets),
        "family": family,
        "parameters": params,
    }
    model = fit("ai4i", family, train, labels, parameters=params)
    raw = model.predict_proba(valid)[:, 1]
    calibrated = score(policy, raw)
    policy["elevated"] = select_threshold(actual, calibrated, missed_cost=5)
    policy["high"] = max(policy["elevated"], select_threshold(actual, calibrated, missed_cost=2))
    policy["training_ranges"] = {
        name: [float(train[name].min()), float(train[name].max())]
        for name in train.select_dtypes(include="number")
    }
    report = {}
    for name, probabilities in {"raw": raw, "sigmoid": calibrated}.items():
        fractions, means = calibration_curve(actual, probabilities, n_bins=7, strategy="quantile")
        report[name] = {
            "brier": float(brier_score_loss(actual, probabilities)),
            "log_loss": float(log_loss(actual, probabilities)),
            "fraction_positive": fractions.tolist(),
            "mean_probability": means.tolist(),
        }
    for name in ("elevated", "high"):
        tn, fp, fn, tp = confusion_matrix(actual, calibrated >= policy[name]).ravel()
        report[name] = {
            "confusion_matrix": [[int(tn), int(fp)], [int(fn), int(tp)]],
            "false_positive_rate": float(fp / (fp + tn)),
            "false_negative_rate": float(fn / (fn + tp)),
        }
    result = {"policy": policy, "validation": report}
    write_json(root / "reports" / "ai4i-calibration.json", result)
    print(json.dumps(result))
    return result


if __name__ == "__main__":
    run()
