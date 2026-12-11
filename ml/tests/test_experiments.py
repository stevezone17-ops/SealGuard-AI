import pytest
from ml.experiments.config import Experiment, fingerprint


def test_configuration_and_canonical_fingerprint():
    assert fingerprint({"b": 1, "a": 2}) == fingerprint({"a": 2, "b": 1})
    assert Experiment("ai4i", "Machine failure", "logistic").seed == 42
    with pytest.raises(ValueError, match="target"):
        Experiment("hydraulic", "unstable", "tree")
    with pytest.raises(ValueError, match="Seed"):
        Experiment("hydraulic", "valve", "tree", -1)
