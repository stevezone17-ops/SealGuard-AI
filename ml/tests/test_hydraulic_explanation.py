import pytest
from ml.experiments.inputs import read_partition
from ml.explainability.hydraulic import explain_hydraulic
from ml.inference.registry import inventory, load_model


def test_real_hydraulic_class_selection_additivity_and_order():
    entries = inventory()
    if "hydraulic-valve" not in entries:
        pytest.skip("Requires trusted local frozen hydraulic artifacts")
    for identifier in ("hydraulic-valve", "hydraulic-pump-leakage"):
        metadata = entries[identifier]
        model = load_model(identifier, metadata)
        frame, _ = read_partition("hydraulic", metadata["target"], "validation")
        frame = frame.iloc[:2]
        for target in model.classes.tolist():
            first = explain_hydraulic(identifier, model, frame, metadata, "test", target)
            assert (
                first["records"]
                == explain_hydraulic(identifier, model, frame, metadata, "test", target)["records"]
            )
            assert all(
                row["additivity_error"] < 1e-4 and row["class"] == str(target)
                for row in first["records"]
            )
        with pytest.raises(ValueError):
            explain_hydraulic(
                identifier, model, frame.iloc[:, ::-1], metadata, "test", model.classes[0]
            )
        with pytest.raises(ValueError):
            explain_hydraulic(identifier, model, frame, metadata, "test", 999)


def test_hydraulic_adapters_with_small_software_fixtures():
    # These are software-correctness fixtures, not scientific model evaluations.
    import pandas as pd
    from ml.training.classifiers import fit

    frame = pd.DataFrame({"fixture_feature": [0.0, 1.0, 2.0, 4.0, 5.0, 6.0, 8.0, 9.0, 10.0] * 2})
    labels = pd.Series([0, 0, 0, 1, 1, 1, 2, 2, 2] * 2)
    for family, identifier in [("tree", "hydraulic-valve"), ("xgboost", "hydraulic-pump-leakage")]:
        parameters = {"max_depth": 3}
        if family == "xgboost":
            parameters["n_estimators"] = 3
        model = fit("hydraulic", family, frame, labels, parameters=parameters)
        metadata = {"family": family, "version": "software-fixture", "features": model.features}
        for target in (0, 1, 2):
            result = explain_hydraulic(
                identifier, model, frame.iloc[:2], metadata, "fixture", target
            )
            assert all(row["additivity_error"] < 1e-4 for row in result["records"])
            assert result["output_space"] == (
                "class_probability" if family == "tree" else "raw_margin"
            )
