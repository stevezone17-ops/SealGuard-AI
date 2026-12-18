"""Frozen hydraulic class attribution: exact path differences or native multiclass TreeSHAP."""

from time import perf_counter

import numpy as np
from ml.explainability.contracts import envelope
from xgboost import DMatrix


def explain_hydraulic(identifier, model, frame, metadata, prediction_id, target_class):
    started = perf_counter()
    if identifier not in {"hydraulic-valve", "hydraulic-pump-leakage"}:
        raise ValueError("Unsupported hydraulic target")
    classes = model.classes.tolist()
    if target_class not in classes:
        raise ValueError("Class absent from frozen model")
    if not 1 <= len(frame) <= 32 or list(frame.columns) != model.features:
        raise ValueError("Frozen ordered contract required")
    selected = classes.index(target_class)
    values = model.transform(frame)
    records = []
    all_terms = []
    if identifier == "hydraulic-valve":
        tree = model.estimator.tree_
        counts = tree.value[:, 0, :]
        probabilities = counts / counts.sum(axis=1, keepdims=True)
        for index, value in enumerate(values):
            node = 0
            terms = np.zeros(len(model.features))
            baseline = float(probabilities[0, selected])
            while tree.children_left[node] != tree.children_right[node]:
                feature = tree.feature[node]
                child = (
                    tree.children_left[node]
                    if value[feature] <= tree.threshold[node]
                    else tree.children_right[node]
                )
                terms[feature] += probabilities[child, selected] - probabilities[node, selected]
                node = child
            output = float(model.predict_proba(frame.iloc[[index]])[0, selected])
            records.append((baseline, terms, output))
            all_terms.append(terms)
        method = "decision-tree-path-differences"
        space = "class_probability"
        reference = "Root-node weighted training class distribution; not SHAP or causal effects"
    else:
        matrix = DMatrix(values)
        booster = model.estimator.get_booster()
        terms = booster.predict(matrix, pred_contribs=True)
        margins = booster.predict(matrix, output_margin=True)
        if terms.shape != (len(frame), len(classes), len(model.features) + 1):
            raise ValueError("Unexpected multiclass dimensions")
        for index in range(len(frame)):
            row = terms[index, selected]
            records.append((float(row[-1]), row[:-1], float(margins[index, selected])))
            all_terms.append(row[:-1])
        method = "multiclass-native-treeshap"
        space = "raw_margin"
        reference = "Embedded training tree-path cover; multiclass raw margin, not probability"
    output = []
    for index, (baseline, terms, value) in enumerate(records):
        error = abs(baseline + float(np.sum(terms)) - value)
        if not np.isfinite(terms).all() or error > 1e-4:
            raise ValueError("Additivity failed")
        output.append(
            {
                "baseline": baseline,
                "explained_output": value,
                "class": str(target_class),
                "additivity_error": error,
                "features": [
                    {
                        "feature": name,
                        "label": name,
                        "unit": "engineered hydraulic feature",
                        "value": float(frame.iloc[index][name]),
                        "contribution": float(term),
                    }
                    for name, term in zip(model.features, terms, strict=True)
                ],
            }
        )
    return {
        **envelope(
            identifier, metadata, prediction_id, (perf_counter() - started) * 1000, "supported"
        ),
        "method": method,
        "output_space": space,
        "reference": reference,
        "contribution_units": space,
        "records": output,
        "global": dict(zip(model.features, np.abs(all_terms).mean(axis=0).tolist(), strict=True)),
        "sample_count": len(frame),
    }
