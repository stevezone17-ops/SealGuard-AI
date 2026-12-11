import pandas as pd
from ml.evaluation.robustness import blocked


def test_blocks_preserve_order_and_report_single_class():
    frame = pd.DataFrame({"x": range(16)}, index=range(1, 17))
    labels = pd.Series([0] * 4 + [1] * 12, index=frame.index)
    folds = blocked(frame, labels)
    assert folds[0]["metrics"] is None
    assert folds[0]["unseen"] == [1]
    for fold in folds:
        assert max(fold["assignment"]["train"]) < min(fold["assignment"]["validation"])
