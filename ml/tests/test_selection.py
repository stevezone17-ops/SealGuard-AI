import pandas as pd
from ml.training.selection import folds, objective


def test_search_blocks_and_balanced_objective():
    labels = pd.Series([0, 1] * 50)
    for train, valid in folds(labels.to_frame(), labels):
        assert max(train) + 8 < min(valid)
    assert objective({"macro_f1": 0.2, "balanced_accuracy": 0.4, "average_precision": 0.7}) == 0.5
