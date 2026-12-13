"""Fit and measure deterministic tabular classifiers on development partitions."""

import argparse
from dataclasses import dataclass
from time import perf_counter

import numpy as np
import pandas as pd
from ml.datasets.registry import data_root, write_json
from ml.evaluation.metrics import evaluate
from ml.experiments.config import TARGETS, Experiment, record
from ml.experiments.inputs import read_partition
from ml.preprocessing.tabular import fit_training, predictors
from ml.training.hydraulic import target_coverage
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.utils.class_weight import compute_sample_weight
from threadpoolctl import threadpool_limits
from xgboost import XGBClassifier

FAMILIES = ("logistic", "tree", "forest", "svm", "xgboost")


@dataclass
class Classifier:
    dataset: str
    classes: np.ndarray
    preprocessor: object
    estimator: object
    features: list[str]

    def transform(self, frame: pd.DataFrame) -> np.ndarray:
        if list(frame.columns) != self.features:
            raise ValueError("Predictors do not match the trained feature schema")
        prepared = predictors(frame) if self.dataset == "ai4i" else frame
        return self.preprocessor.transform(prepared)

    def predict(self, frame: pd.DataFrame) -> np.ndarray:
        return self.classes[self.estimator.predict(self.transform(frame)).astype(int)]

    def predict_proba(self, frame: pd.DataFrame) -> np.ndarray:
        return self.estimator.predict_proba(self.transform(frame))


def fit(
    dataset: str,
    family: str,
    frame: pd.DataFrame,
    labels: pd.Series,
    *,
    seed: int = 42,
    parameters: dict | None = None,
) -> Classifier:
    factories = {
        "logistic": LogisticRegression(max_iter=1000, random_state=seed),
        "tree": DecisionTreeClassifier(max_depth=6, random_state=seed),
        "forest": RandomForestClassifier(
            n_estimators=80, max_depth=12, random_state=seed, n_jobs=1
        ),
        "svm": SVC(probability=True, random_state=seed),
        "xgboost": XGBClassifier(n_estimators=80, max_depth=4, random_state=seed, n_jobs=1),
    }
    classes, encoded = np.unique(labels, return_inverse=True)
    if len(classes) < 2:
        raise ValueError("At least two training classes are required")
    with threadpool_limits(limits=2):
        preprocessor = fit_training(frame) if dataset == "ai4i" else StandardScaler().fit(frame)
        model = Classifier(dataset, classes, preprocessor, factories[family], list(frame.columns))
        model.estimator.set_params(**(parameters or {}))
        weights = compute_sample_weight("balanced", encoded)
        model.estimator.fit(model.transform(frame), encoded, sample_weight=weights)
    return model


def measure(model: Classifier, frame: pd.DataFrame, target: pd.Series) -> dict:
    classes = sorted(set(model.classes.tolist()) | set(target))
    tick = perf_counter()
    predicted = model.predict(frame)
    latency = (perf_counter() - tick) * 1000 / len(frame)
    scores = model.predict_proba(frame)[:, -1] if len(classes) == len(model.classes) == 2 else None
    return {
        **evaluate(target, predicted, classes=classes, scores=scores),
        "unsupported_classes": sorted(set(classes) - set(model.classes.tolist())),
        "prediction_ms_per_record_batch": latency,
    }


def compare(dataset: str) -> list[dict]:
    comparison = []
    for target in TARGETS[dataset]:
        train, labels = read_partition(dataset, target, "train")
        valid, y_valid = read_partition(dataset, target, "validation")
        for family in FAMILIES:
            tick = perf_counter()
            model = fit(dataset, family, train, labels)
            elapsed = perf_counter() - tick
            result = measure(model, valid, y_valid)
            if dataset == "hydraulic":
                result.update(target_coverage(target, model.classes))
            metadata = Experiment(dataset, target, family).describe(
                parameters={
                    name: "NaN" if isinstance(value, float) and np.isnan(value) else value
                    for name, value in model.estimator.get_params().items()
                },
                feature_names=model.features,
                preprocessing="Phase 2 predictor transform" if dataset == "ai4i" else "scaler",
                metrics=["macro_f1", "balanced_accuracy", "mcc", "average_precision"],
            )
            result.update(
                training_seconds=elapsed, feature_count=model.transform(train.iloc[:1]).shape[1]
            )
            record(metadata, result)
            row = {
                "dataset": dataset,
                "target": target,
                "family": family,
                **result,
                "experiment_id": metadata["experiment_id"],
            }
            comparison.append(row)
            print(dataset, target, family, round(result["macro_f1"], 4), flush=True)
    write_json(data_root() / "reports" / f"{dataset}-comparison.json", comparison)
    return comparison


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=["ai4i", "hydraulic"])
    compare(parser.parse_args().dataset)
