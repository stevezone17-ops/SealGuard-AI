"""Bounded chronological search and validation selection."""

import argparse
import json
from time import perf_counter

import numpy as np
from ml.datasets.registry import data_root, write_json
from ml.experiments.config import TARGETS
from ml.experiments.inputs import read_partition
from ml.training.classifiers import fit, measure
from sklearn.model_selection import ParameterGrid, TimeSeriesSplit

GRIDS = {
    "logistic": {"C": [0.25, 1.0]},
    "tree": {"max_depth": [4, 6]},
    "forest": {"max_depth": [8, 12]},
    "svm": {"C": [0.5, 1.0]},
    "xgboost": {"max_depth": [3, 4]},
}


def folds(frame, labels):
    return [
        (train, valid)
        for train, valid in TimeSeriesSplit(n_splits=3, gap=8).split(frame)
        if labels.iloc[train].nunique() >= 2
    ]


def objective(metrics: dict) -> float:
    score = (metrics["macro_f1"] + metrics["balanced_accuracy"]) / 2
    if metrics["average_precision"] is not None:
        score = (score + metrics["average_precision"]) / 2
    return score


def run(dataset: str) -> list[dict]:
    results = []
    for target in TARGETS[dataset]:
        train, labels = read_partition(dataset, target, "train")
        valid, actual = read_partition(dataset, target, "validation")
        blocks = folds(train, labels)
        candidates = []
        for family, grid in GRIDS.items():
            tick = perf_counter()
            trials = []
            for params in ParameterGrid(grid):
                scores = []
                for left, right in blocks:
                    model = fit(
                        dataset, family, train.iloc[left], labels.iloc[left], parameters=params
                    )
                    scores.append(objective(measure(model, train.iloc[right], labels.iloc[right])))
                trials.append(
                    {
                        "parameters": params,
                        "scores": scores,
                        "mean": float(np.mean(scores)) if scores else None,
                    }
                )
            best = max(trials, key=lambda row: row["mean"] if row["mean"] is not None else -1)
            model = fit(dataset, family, train, labels, parameters=best["parameters"])
            metrics = measure(model, valid, actual)
            candidates.append(
                {
                    "family": family,
                    "parameters": best["parameters"],
                    "trials": trials,
                    "validation": metrics,
                    "utility": objective(metrics),
                    "seconds": perf_counter() - tick,
                }
            )
        ranked = sorted(candidates, key=lambda row: row["utility"], reverse=True)
        close = [row for row in ranked if ranked[0]["utility"] - row["utility"] <= 0.005]
        order = list(GRIDS)
        winner = min(close, key=lambda row: order.index(row["family"]))
        results.append(
            {
                "target": target,
                "seed": 42,
                "strategy": "three expanding folds with gap 8",
                "eligible_folds": len(blocks),
                "selected": winner,
                "candidates": candidates,
            }
        )
        print(dataset, target, winner["family"], round(winner["utility"], 4), flush=True)
    write_json(data_root() / "reports" / f"{dataset}-selection.json", results)
    return results


def select_detector(dataset: str) -> dict:
    path = data_root() / "reports" / f"{dataset}-anomaly-comparison.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    return max(rows, key=lambda row: (row["average_precision"], row["mcc"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=tuple(TARGETS))
    run(parser.parse_args().dataset)
