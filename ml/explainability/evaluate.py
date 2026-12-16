"""Generate bounded validation explanations from the frozen registry, never retrain."""

import json
from time import perf_counter

import numpy as np
from ml.datasets.registry import data_root, write_json
from ml.explainability.tree import explain
from ml.inference.registry import load_model


def run():
    root = data_root()
    metadata = json.loads((root / "models/registry.json").read_text())["ai4i"]
    model = load_model("ai4i", metadata)
    from ml.experiments.inputs import read_partition

    frame, _ = read_partition("ai4i", "Machine failure", "validation")
    frame = frame.iloc[:64]
    report = explain(model, frame, metadata, "validation-global")
    times = []
    for _ in range(10):
        start = perf_counter()
        repeat = explain(model, frame.iloc[:1], metadata, "timing")
        times.append((perf_counter() - start) * 1000)
    perturbed = frame.iloc[:1].copy()
    perturbed["Torque [Nm]"] += 0.01
    bounded = explain(model, perturbed, metadata, "stability")
    original = report["records"][0]
    difference = max(
        abs(a["contribution"] - b["contribution"])
        for a, b in zip(original["features"], bounded["records"][0]["features"], strict=True)
    )
    report["evaluation"] = {
        "partition": "validation",
        "repetitions": 10,
        "warmup": "64-row global computation before timings",
        "median_ms": float(np.median(times)),
        "p95_ms": float(np.percentile(times, 95)),
        "repeatability_max_abs": max(
            abs(a["contribution"] - b["contribution"])
            for a, b in zip(original["features"], repeat["records"][0]["features"], strict=True)
        ),
        "torque_perturbation_nm": 0.01,
        "perturbation_max_attribution_change": difference,
        "max_additivity_error": max(row["additivity_error"] for row in report["records"]),
    }
    write_json(root / "reports/phase8-global-shap.json", report)
    print(json.dumps(report["evaluation"]))
    return report


if __name__ == "__main__":
    run()
