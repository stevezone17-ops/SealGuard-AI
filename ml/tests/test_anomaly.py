import numpy as np
import pandas as pd
from ml.training.anomaly import fit_detector, select_threshold


def test_anomaly_score_and_threshold():
    train = pd.DataFrame({"x": np.linspace(-1, 1, 80)})
    detector = fit_detector("hydraulic", "local_outlier_factor", train)
    samples = pd.DataFrame({"x": [0.0, 20.0]})
    scores = detector.score(samples)
    cutoff = select_threshold([0, 1], scores)
    assert (scores >= cutoff).tolist() == [False, True]
