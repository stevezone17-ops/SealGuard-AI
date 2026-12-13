"""Development explanations for the selected AI4I estimator."""

import json

import numpy as np
from ml.datasets.registry import data_root, write_json
from ml.evaluation.calibration import TARGET
from ml.experiments.inputs import read_partition
from ml.training.classifiers import fit
from sklearn.inspection import permutation_importance
from xgboost import DMatrix


def tree_contributions(model, frame):
    values = model.transform(frame)
    booster = model.estimator.get_booster()
    matrix = DMatrix(values)
    contributions = booster.predict(matrix, pred_contribs=True)
    if not np.allclose(
        contributions.sum(axis=1), booster.predict(matrix, output_margin=True), atol=1e-4
    ):
        raise ValueError("TreeSHAP contributions did not reconstruct the raw score")
    return contributions


def run():
    root = data_root()
    choice = json.loads((root / "reports/ai4i-selection.json").read_text())[0]["selected"]
    train, labels = read_partition("ai4i", TARGET, "train")
    valid, actual = read_partition("ai4i", TARGET, "validation")
    model = fit("ai4i", choice["family"], train, labels, parameters=choice["parameters"])
    positions = np.sort(np.random.default_rng(42).choice(len(valid), 512, replace=False))
    sample = valid.iloc[positions]
    values = model.transform(sample)
    names = model.preprocessor.get_feature_names_out().tolist()
    perm = permutation_importance(
        model.estimator,
        values,
        actual.iloc[positions],
        scoring="average_precision",
        n_repeats=3,
        random_state=42,
    )
    report = {
        "method": "permutation average precision",
        "feature_names": names,
        "global": dict(zip(names, perm.importances_mean.tolist(), strict=True)),
        "local": [],
        "sample_count": len(sample),
        "seed": 42,
    }
    if choice["family"] == "xgboost":
        contributions = tree_contributions(model, sample.iloc[:16])
        report["local_method"] = "TreeSHAP raw margin"
        report["local"] = [
            {
                "id": int(index),
                "base": float(row[-1]),
                "contributions": dict(zip(names, row[:-1].tolist(), strict=True)),
            }
            for index, row in zip(sample.index[: len(contributions)], contributions, strict=True)
        ]
    write_json(root / "reports/ai4i-explanations.json", report)
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    best = sorted(report["global"], key=report["global"].get)[-8:]
    figure, axes = plt.subplots(figsize=(8, 4))
    axes.barh(best, [report["global"][name] for name in best])
    axes.set_xlabel("Average precision decrease after permutation")
    figure.tight_layout()
    figure.savefig(root / "reports/ai4i-feature-importance.png")
    plt.close(figure)
    print(report["global"])
    return report


if __name__ == "__main__":
    run()
