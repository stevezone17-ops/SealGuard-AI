"""Freeze local artifacts, then evaluate the immutable held-out partition."""

import argparse
import json
from datetime import UTC, datetime
from tempfile import NamedTemporaryFile
from time import perf_counter

import joblib
import numpy as np
from ml.datasets.acquisition import sha256
from ml.datasets.registry import data_root, write_json
from ml.evaluation.calibration import score
from ml.evaluation.metrics import evaluate
from ml.experiments.config import Experiment, fingerprint
from ml.experiments.inputs import read_partition
from ml.inference.registry import directory, inventory, load_model
from ml.training.anomaly import NORMAL, fit_detector
from ml.training.classifiers import fit, measure
from ml.training.hydraulic import target_coverage
from ml.training.selection import select_detector
from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss, log_loss, precision_recall_curve, roc_curve


def report(name):
    return json.loads((data_root() / "reports" / name).read_text(encoding="utf-8"))


def freeze():
    root = directory()
    root.mkdir(parents=True, exist_ok=True)
    if inventory():
        raise ValueError("An existing registry is frozen. Use a separate data root for a new run.")
    entries = {}
    for dataset in ("ai4i", "hydraulic"):
        for row in report(f"{dataset}-selection.json"):
            target, choice = row["target"], row["selected"]
            identifier = dataset if dataset == "ai4i" else f"hydraulic-{target.replace('_', '-')}"
            train, labels = read_partition(dataset, target, "train")
            tick = perf_counter()
            model = fit(dataset, choice["family"], train, labels, parameters=choice["parameters"])
            duration = perf_counter() - tick
            policy = report("ai4i-calibration.json")["policy"] if dataset == "ai4i" else None
            if policy and (policy["family"], policy["parameters"]) != (
                choice["family"],
                choice["parameters"],
            ):
                raise ValueError("Calibration and selected model differ")
            coverage = target_coverage(target, model.classes) if dataset == "hydraulic" else {}
            entries[identifier] = persist(
                identifier,
                dataset,
                target,
                choice["family"],
                choice["parameters"],
                model,
                choice["validation"],
                duration,
                {"calibration": policy, **coverage},
            )
        target, normal_label = NORMAL[dataset]
        choice = select_detector(dataset)
        train, labels = read_partition(dataset, target, "train")
        tick = perf_counter()
        model = fit_detector(dataset, choice["method"], train.loc[labels == normal_label])
        identifier = f"{dataset}-anomaly"
        entries[identifier] = persist(
            identifier,
            dataset,
            target,
            choice["method"],
            {},
            model,
            choice,
            perf_counter() - tick,
            {"threshold": choice["threshold"], "normal_label": normal_label},
        )
    write_json(root / "registry.json", entries)
    print("Frozen", ", ".join(entries))


def persist(identifier, dataset, target, family, parameters, model, validation, duration, policy):
    root = directory()
    spec = Experiment(dataset, target, family).describe(
        parameters=parameters,
        feature_names=model.features,
        preprocessing="phase2-v1",
        metrics=["macro_f1", "balanced_accuracy", "average_precision"],
    )
    with NamedTemporaryFile(dir=root, suffix=".joblib", delete=False) as handle:
        temporary = root / handle.name
    try:
        joblib.dump(model, temporary, compress=3)
        digest = sha256(temporary)
        size = temporary.stat().st_size
        temporary.replace(root / f"{identifier}-{digest}.joblib")
    finally:
        temporary.unlink(missing_ok=True)
    return {
        **spec,
        **policy,
        "id": identifier,
        "version": fingerprint([spec, policy, digest])[:16],
        "artifact_sha256": digest,
        "artifact_bytes": size,
        "validation": validation,
        "training_seconds": duration,
        "trained_at": datetime.now(UTC).isoformat(),
        "supported_classes": model.classes.tolist() if hasattr(model, "classes") else [0, 1],
        "limitation": (
            "Synthetic benchmark"
            if dataset == "ai4i"
            else "One controlled experimental rig; limited transfer evidence"
        ),
    }


def evaluate_frozen():
    entries = inventory()
    if not entries:
        raise ValueError("Freeze models before opening held-out samples")
    if all("test" in item for item in entries.values()):
        raise ValueError("Held-out evaluation is already recorded")
    for identifier, item in entries.items():
        if "test" in item:
            continue
        model = load_model(identifier, item)
        test, actual = read_partition(item["dataset"], item["target"], "test", held_out=True)
        scores = None
        if "threshold" in item:
            truth = np.asarray(actual != item["normal_label"], dtype=int)
            scores = model.score(test)
            result = evaluate(truth, scores >= item["threshold"], classes=[0, 1], scores=scores)
        else:
            truth = actual
            result = measure(model, test, actual)
            if policy := item.get("calibration"):
                scores = score(policy, model.predict_proba(test)[:, 1])
                result.update(
                    evaluate(truth, scores >= policy["elevated"], classes=[0, 1], scores=scores)
                )
                observed, predicted = calibration_curve(truth, scores, n_bins=7)
                result["calibration"] = {
                    "brier": float(brier_score_loss(truth, scores)),
                    "log_loss": float(log_loss(truth, scores)),
                    "observed": observed.tolist(),
                    "predicted": predicted.tolist(),
                }
        if scores is not None and len(set(truth)) == 2:
            result["precision_recall"] = [
                x.tolist() for x in precision_recall_curve(truth, scores)[:2]
            ]
            result["roc"] = [x.tolist() for x in roc_curve(truth, scores)[:2]]
        tick = perf_counter()
        for _ in range(10):
            (model.score if "threshold" in item else model.predict)(test.iloc[:1])
        result["single_prediction_ms"] = (perf_counter() - tick) * 100
        item["test"] = result
        write_json(directory() / "registry.json", entries)
        print(identifier, round(result["macro_f1"], 4), item["artifact_bytes"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("freeze", "evaluate"))
    {"freeze": freeze, "evaluate": evaluate_frozen}[parser.parse_args().stage]()
