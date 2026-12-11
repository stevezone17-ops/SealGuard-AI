import pandas as pd
import pytest
from ml.datasets import ai4i


def sample():
    return pd.DataFrame(
        [[1, "L1", "L", 300.1, 310.2, 1400, 40, 2, 1, 1, 0, 0, 0, 0]],
        columns=ai4i.COLUMNS,
    )


def test_contract_and_leakage():
    frame = sample()
    ai4i.validate(frame, expected=1)
    features, targets = ai4i.separate(frame)
    assert list(features.columns) == ai4i.FEATURES
    assert targets.tolist() == [1]


@pytest.mark.parametrize(
    "column,value",
    [
        ("Machine failure", 2),
        ("Torque [Nm]", float("inf")),
        ("Air temperature [K]", float("nan")),
        ("Type", "X"),
    ],
)
def test_rejects_invalid_source_values(column, value):
    with pytest.raises(ValueError):
        ai4i.validate(sample().assign(**{column: value}), expected=1)


def test_rejects_missing_columns_and_duplicate_rows():
    frame = sample()
    with pytest.raises(ValueError, match="columns"):
        ai4i.validate(frame.drop(columns="RNF"), expected=1)
    with pytest.raises(ValueError, match="Duplicate"):
        ai4i.validate(pd.concat([frame, frame]), expected=2)
