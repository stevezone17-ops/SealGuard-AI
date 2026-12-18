import numpy as np
import pytest
from ml.datasets.registry import data_root
from ml.experiments.inputs import read_partition
from ml.explainability.tree import explain
from ml.inference.registry import inventory, load_model


def test_real_frozen_tree_additivity_repeatability_and_order():
    metadata = inventory().get("ai4i")
    if not metadata:
        pytest.skip("Local trusted frozen artifact required")
    model = load_model("ai4i", metadata, root=data_root() / "models")
    frame, _ = read_partition("ai4i", "Machine failure", "validation")
    first = explain(model, frame.iloc[:2], metadata, "test")
    second = explain(model, frame.iloc[:2], metadata, "test")
    assert first["records"] == second["records"]
    assert first["sample_count"] == 2
    assert first["output_space"] == "raw_margin"
    for row in first["records"]:
        assert np.isclose(
            row["baseline"] + sum(x["contribution"] for x in row["features"]),
            row["explained_output"],
            atol=1e-4,
        )
    with pytest.raises(ValueError):
        explain(model, frame.iloc[:1, ::-1], metadata, "test")
    with pytest.raises(ValueError):
        explain(model, frame.iloc[:129], metadata, "test")
