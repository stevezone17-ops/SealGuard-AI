import pytest
from ml.training.hydraulic import target_coverage


def test_primary_cooler_coverage():
    result = target_coverage("cooler", [3, 20, 20])
    assert result["coverage"] == "partial"
    assert result["missing_training_classes"] == [100]
    with pytest.raises(ValueError, match="target"):
        target_coverage("unstable", [0, 1])
