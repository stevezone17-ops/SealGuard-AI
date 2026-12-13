"""Evaluate predeclared dummy baselines against each validation block."""

from ml.evaluation.metrics import evaluate
from ml.experiments.config import TARGETS, Experiment, record
from ml.experiments.inputs import read_partition
from sklearn.dummy import DummyClassifier


def run() -> None:
    for dataset, targets in TARGETS.items():
        for target in targets:
            train, y_train = read_partition(dataset, target, "train")
            valid, y_valid = read_partition(dataset, target, "validation")
            classes = sorted(set(y_train) | set(y_valid))
            for strategy in ("most_frequent", "prior"):
                model = DummyClassifier(strategy=strategy, random_state=42).fit(train, y_train)
                scores = model.predict_proba(valid)[:, -1] if len(classes) == 2 else None
                result = evaluate(y_valid, model.predict(valid), classes=classes, scores=scores)
                result["unsupported_classes"] = sorted(set(classes) - set(y_train))
                spec = Experiment(dataset, target, f"dummy_{strategy}")
                metadata = spec.describe(
                    parameters=model.get_params(),
                    feature_names=list(train.columns),
                    preprocessing="none; feature values are ignored",
                    metrics=["balanced_accuracy", "macro_f1", "mcc", "average_precision"],
                )
                record(metadata, result)
                print(
                    dataset,
                    target,
                    strategy,
                    round(result["macro_f1"], 4),
                    result["unsupported_classes"],
                )


if __name__ == "__main__":
    run()
