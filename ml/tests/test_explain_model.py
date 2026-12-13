import pandas as pd
from ml.evaluation.explain import tree_contributions
from ml.training.classifiers import fit


def test_tree_shap_reports_one_contribution_per_feature_and_base():
    frame = pd.DataFrame({"v": [0, 1, 9, 10] * 5})
    model = fit(
        "hydraulic", "xgboost", frame, pd.Series([0, 0, 1, 1] * 5), parameters={"n_estimators": 3}
    )
    result = tree_contributions(model, frame.iloc[:2])
    assert result.shape == (2, 2)
