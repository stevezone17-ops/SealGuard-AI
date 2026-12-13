from ml.evaluation.calibration import category, score


def test_policy_boundaries_and_abstention():
    policy = {"elevated": 0.2, "high": 0.5, "slope": 1, "intercept": 0}
    assert category(0.2, policy) == "Elevated risk"
    assert category(0.5, policy) == "High risk"
    assert category(0.8, policy, in_range=False) == "Insufficient evidence"
    assert abs(score(policy, [0.25])[0] - 0.25) < 1e-12
