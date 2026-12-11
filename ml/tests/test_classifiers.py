import pandas as pd
from ml.training.classifiers import fit, measure


def test_determinism_and_unseen_class():
    values = pd.DataFrame({"pressure": [1, 2, 8, 9]})
    labels = pd.Series([20, 20, 100, 100])
    first = fit("hydraulic", "tree", values, labels)
    second = fit("hydraulic", "tree", values, labels)
    assert first.predict(values).tolist() == second.predict(values).tolist() == labels.tolist()
    assert measure(first, values, pd.Series([3, 20, 100, 100]))["unsupported_classes"] == [3]
