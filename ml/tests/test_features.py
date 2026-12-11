import numpy as np
import pandas as pd
import pytest
from ml.datasets.ai4i import FEATURES
from ml.features.sensors import channel_features
from ml.preprocessing.tabular import fit_training, predictors


def test_ramp_features_and_sampling():
    result = channel_features(np.array([[0.0, 1.0, 2.0, 3.0]]), 10)
    assert result["mean"][0] == 1.5
    assert result["slope_per_second"][0] == pytest.approx(10)
    assert result["signal_energy"][0] == 1.4
    with pytest.raises(ValueError):
        channel_features(np.array([[0.0, np.nan, 0.0]]), 1)


def test_train_only_fit_and_unknown_category():
    train = pd.DataFrame(
        [["L", 300, 310, 60, 10, 4], ["M", 302, 312, 120, 20, 6]], columns=FEATURES
    )
    held = pd.DataFrame([["H", 400, 415, 60, 10, np.nan]], columns=FEATURES)
    transform = fit_training(train)
    output = transform.transform(predictors(held))
    assert output.shape == (1, 9)
    assert output[0, 0] == 99
    assert output[0, 4] == 0
    assert (output[0, -2:] == 0).all()
    with pytest.raises(ValueError):
        predictors(train.assign(TWF=0))
