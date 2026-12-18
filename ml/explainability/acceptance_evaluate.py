import json
from pathlib import Path
from time import perf_counter

import numpy as np
from ml.experiments.inputs import read_partition
from ml.explainability.hydraulic import explain_hydraulic
from ml.explainability.tree import explain
from ml.inference.registry import inventory, load_model
from scipy.stats import spearmanr


def run():
    registry = inventory()
    summary = {}
    for identifier, target in [
        ("hydraulic-valve", "Valve condition"),
        ("hydraulic-pump-leakage", "Internal pump leakage"),
    ]:
        metadata = registry[identifier]
        model = load_model(identifier, metadata)
        frame, _ = read_partition("hydraulic", metadata["target"], "validation")
        frame = frame.iloc[:8]
        report = []
        for target_class in model.classes.tolist():
            tick = perf_counter()
            first = explain_hydraulic(
                identifier, model, frame, metadata, "evaluation", target_class
            )
            latency = (perf_counter() - tick) * 1000
            repeat = explain_hydraulic(
                identifier, model, frame, metadata, "evaluation", target_class
            )
            report.append(
                {
                    "class": target_class,
                    "rows": 8,
                    "duration_ms": latency,
                    "max_additivity_error": max(r["additivity_error"] for r in first["records"]),
                    "repeatable": first["records"] == repeat["records"],
                    "output_space": first["output_space"],
                }
            )
        summary[identifier] = {"model_digest": metadata["artifact_sha256"], "classes": report}
    metadata = registry["ai4i"]
    model = load_model("ai4i", metadata)
    frame, _ = read_partition("ai4i", "Machine failure", "validation")
    frame = frame.iloc[:16]
    baseline = explain(model, frame, metadata, "stability")
    experiments = []
    for feature, delta in [
        ("Air temperature [K]", 0.1),
        ("Process temperature [K]", 0.1),
        ("Torque [Nm]", 0.1),
        ("Rotational speed [rpm]", 1),
        ("Tool wear [min]", 1),
    ]:
        changed = frame.copy()
        changed[feature] += delta
        result = explain(model, changed, metadata, "stability")
        for i, (before, after) in enumerate(
            zip(baseline["records"], result["records"], strict=True)
        ):
            a = np.array([x["contribution"] for x in before["features"]])
            b = np.array([x["contribution"] for x in after["features"]])
            rank = float(spearmanr(abs(a), abs(b)).statistic)
            experiments.append(
                {
                    "row": i,
                    "feature": feature,
                    "delta": delta,
                    "max_attribution_change": float(abs(a - b).max()),
                    "margin_change": after["explained_output"] - before["explained_output"],
                    "rank_spearman": rank if np.isfinite(rank) else None,
                    "additivity_error": after["additivity_error"],
                    "predicted_class_changed": bool(
                        model.predict(frame.iloc[[i]])[0] != model.predict(changed.iloc[[i]])[0]
                    ),
                }
            )
    summary["ai4i_stability"] = {
        "observations": 16,
        "feature_perturbations": 5,
        "comparisons": len(experiments),
        "max_attribution_change": max(x["max_attribution_change"] for x in experiments),
        "max_margin_change": max(abs(x["margin_change"]) for x in experiments),
        "rank_spearman_min": min(
            x["rank_spearman"] for x in experiments if x["rank_spearman"] is not None
        ),
        "max_additivity_error": max(x["additivity_error"] for x in experiments),
        "class_changes": sum(x["predicted_class_changed"] for x in experiments),
        "raw": experiments,
    }
    Path("data/phase8-acceptance/attribution-evaluation.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(
        json.dumps(
            {
                k: v if k != "ai4i_stability" else {a: b for a, b in v.items() if a != "raw"}
                for k, v in summary.items()
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    run()
