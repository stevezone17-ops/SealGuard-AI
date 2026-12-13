"""Normal-only development experiments for industrial novelty scoring."""

import argparse
from dataclasses import dataclass
from time import perf_counter

import numpy as np
import pandas as pd
from ml.datasets.registry import data_root, write_json
from ml.evaluation.metrics import evaluate
from ml.experiments.config import Experiment, record
from ml.experiments.inputs import read_partition
from ml.preprocessing.tabular import fit_training, predictors
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM
from threadpoolctl import threadpool_limits

NORMAL = {"ai4i": ("Machine failure", 0), "hydraulic": ("valve", 100)}
METHODS = ("isolation_forest", "one_class_svm", "local_outlier_factor")


@dataclass
class Detector:
    dataset: str
    features: list[str]
    preprocessor: object
    estimator: object

    def score(self, frame: pd.DataFrame) -> np.ndarray:
        if list(frame.columns) != self.features:
            raise ValueError("Predictors do not match the anomaly feature schema")
        prepared = predictors(frame) if self.dataset == "ai4i" else frame
        return -self.estimator.score_samples(self.preprocessor.transform(prepared))


def fit_detector(
    dataset: str, method: str, normal: pd.DataFrame, parameters: dict | None = None
) -> Detector:
    if len(normal) < 3:
        raise ValueError("At least three normal training records are required")
    candidates = {
        "isolation_forest": IsolationForest(
            n_estimators=64, max_samples=256, random_state=42, n_jobs=1
        ),
        "one_class_svm": OneClassSVM(nu=0.08),
        "local_outlier_factor": LocalOutlierFactor(
            n_neighbors=min(20, len(normal) - 1), novelty=True, n_jobs=1
        ),
    }
    estimator = candidates[method].set_params(**(parameters or {}))
    with threadpool_limits(limits=2):
        if dataset == "ai4i":
            transform = fit_training(normal)
            values = transform.transform(predictors(normal))
        else:
            transform = StandardScaler()
            values = transform.fit_transform(normal)
        estimator.fit(values)
    return Detector(dataset, list(normal.columns), transform, estimator)


def select_threshold(truth: np.ndarray, scores: np.ndarray, *, missed_cost: int = 5) -> float:
    truth, scores = np.asarray(truth), np.asarray(scores)
    if len(truth) != len(scores) or set(truth) != {0, 1} or not np.isfinite(scores).all():
        raise ValueError("Threshold selection requires both classes and finite scores")
    candidates = np.unique(np.r_[scores, np.nextafter(scores.max(), np.inf)])
    best = min(
        candidates,
        key=lambda cutoff: (
            missed_cost * np.count_nonzero((scores < cutoff) & (truth == 1))
            + np.count_nonzero((scores >= cutoff) & (truth == 0)),
            -cutoff,
        ),
    )
    return float(best)


def run(selected: tuple[str, ...] = tuple(NORMAL)) -> list[dict]:
    rows = []
    for dataset in selected:
        target, normal_label = NORMAL[dataset]
        train, y_train = read_partition(dataset, target, "train")
        valid, y_valid = read_partition(dataset, target, "validation")
        truth = np.asarray(y_valid != normal_label, dtype=int)
        for method in METHODS:
            tick = perf_counter()
            detector = fit_detector(dataset, method, train.loc[y_train == normal_label])
            elapsed = perf_counter() - tick
            scores = detector.score(valid)
            threshold = select_threshold(truth, scores)
            result = evaluate(truth, scores >= threshold, classes=[0, 1], scores=scores)
            metadata = Experiment(dataset, target, method).describe(
                parameters=detector.estimator.get_params(),
                feature_names=detector.features,
                preprocessing="normal training samples only",
                metrics=["average_precision", "mcc"],
            )
            row = {
                "dataset": dataset,
                "target": target,
                "method": method,
                "threshold": threshold,
                "training_seconds": elapsed,
                "normal_training_records": int((y_train == normal_label).sum()),
                "score_quantiles": {
                    str(label): np.quantile(
                        scores[truth == label], [0, 0.25, 0.5, 0.75, 1]
                    ).tolist()
                    for label in (0, 1)
                },
                **result,
            }
            record(metadata, row)
            rows.append(row)
            print(dataset, method, round(result["average_precision"], 4), flush=True)
    for dataset in selected:
        report = [row for row in rows if row["dataset"] == dataset]
        write_json(data_root() / "reports" / f"{dataset}-anomaly-comparison.json", report)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", nargs="?", choices=tuple(NORMAL))
    args = parser.parse_args()
    run((args.dataset,) if args.dataset else tuple(NORMAL))
