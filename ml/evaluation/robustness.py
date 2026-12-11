"""Development-only assessment of chronological coverage and channel sensitivity."""

from collections import Counter

import pandas as pd
from ml.datasets.registry import data_root, write_json
from ml.experiments.config import TARGETS, fingerprint
from ml.experiments.inputs import read_partition
from ml.training.classifiers import fit, measure
from sklearn.model_selection import TimeSeriesSplit

FLAGGED = ("PS1_", "PS2_", "PS3_", "PS4_", "FS1_")


def blocked(frame: pd.DataFrame, target: pd.Series) -> list[dict]:
    results = []
    for train, valid in TimeSeriesSplit(n_splits=3).split(frame):
        training = target.iloc[train]
        validation = target.iloc[valid]
        assignment = {
            "train": frame.index[train].tolist(),
            "validation": frame.index[valid].tolist(),
        }
        result = {
            "assignment": assignment,
            "split_sha256": fingerprint(assignment),
            "train_coverage": dict(Counter(training)),
            "validation_coverage": dict(Counter(validation)),
            "unseen": sorted(set(validation) - set(training)),
            "metrics": None,
        }
        if training.nunique() >= 2:
            model = fit("hydraulic", "tree", frame.iloc[train], training)
            result["metrics"] = measure(model, frame.iloc[valid], validation)
        results.append(result)
    return results


def run() -> dict:
    results = {}
    for target in TARGETS["hydraulic"]:
        train, y_train = read_partition("hydraulic", target, "train")
        valid, y_valid = read_partition("hydraulic", target, "validation")
        reduced = [column for column in train if not column.startswith(FLAGGED)]
        sensitivity = {
            label: measure(
                fit("hydraulic", "tree", train[columns], y_train), valid[columns], y_valid
            )
            for label, columns in (("all_channels", list(train)), ("exclude_flagged", reduced))
        }
        results[target] = {
            "blocked_development": blocked(train, y_train),
            "sensitivity": sensitivity,
        }
        print(target, {key: round(value["macro_f1"], 4) for key, value in sensitivity.items()})
    write_json(data_root() / "reports" / "hydraulic-robustness.json", results)
    return results


if __name__ == "__main__":
    run()
