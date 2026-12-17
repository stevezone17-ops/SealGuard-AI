"""Bounded frozen-booster TreeSHAP, retaining transformed feature meanings."""

from time import perf_counter

import numpy as np
from ml.explainability.contracts import compatibility, envelope
from ml.preprocessing.tabular import predictors
from xgboost import DMatrix


def explain(model, frame, metadata, prediction_id):
    started = perf_counter()
    if compatibility("ai4i", metadata)["status"] != "supported":
        raise ValueError("Unsupported model")
    if not 1 <= len(frame) <= 128 or list(frame.columns) != model.features:
        raise ValueError("Expected 1-128 rows in frozen feature order")
    values = model.transform(frame)
    matrix = DMatrix(values)
    booster = model.estimator.get_booster()
    terms = booster.predict(matrix, pred_contribs=True)
    margins = booster.predict(matrix, output_margin=True)
    if terms.ndim != 2 or terms.shape != (len(frame), values.shape[1] + 1):
        raise ValueError("Unsupported output dimensions")
    error = np.abs(terms.sum(axis=1) - margins)
    if not np.isfinite(terms).all() or not np.allclose(
        terms.sum(axis=1), margins, atol=1e-4, rtol=1e-5
    ):
        raise ValueError("Explanation additivity failed")
    names = model.preprocessor.get_feature_names_out().tolist()
    original = predictors(frame)
    records = []
    for position in range(len(frame)):
        contributions = []
        for name, value in zip(names, terms[position, :-1], strict=True):
            field = name.split("__", 1)[-1]
            raw = original.iloc[position].get(field)
            if field.startswith("Type_"):
                raw = int(original.iloc[position]["Type"] == field.removeprefix("Type_"))
            unit = field.rsplit("[", 1)[-1].rstrip("]") if "[" in field else "category"
            contributions.append(
                {
                    "feature": name,
                    "label": field,
                    "unit": unit,
                    "value": raw.item() if hasattr(raw, "item") else raw,
                    "contribution": float(value),
                }
            )
        records.append(
            {
                "baseline": float(terms[position, -1]),
                "explained_output": float(margins[position]),
                "class": str(model.classes[1]),
                "additivity_error": float(error[position]),
                "features": contributions,
            }
        )
    return {
        **envelope("ai4i", metadata, prediction_id, (perf_counter() - started) * 1000, "supported"),
        "records": records,
        "global": dict(zip(names, np.abs(terms[:, :-1]).mean(axis=0).tolist(), strict=True)),
        "sample_count": len(frame),
        "additivity_atol": 1e-4,
        "additivity_rtol": 1e-5,
    }
