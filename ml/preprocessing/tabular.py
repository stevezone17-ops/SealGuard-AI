"""Prepare permitted AI4I features and fit transforms on training rows."""

import numpy as np
import pandas as pd
from ml.datasets import ai4i
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DERIVED = ["Temperature difference [K]", "Mechanical power [W]"]


def predictors(frame: pd.DataFrame) -> pd.DataFrame:
    if list(frame.columns) != ai4i.FEATURES:
        raise ValueError("Expected exactly the permitted AI4I predictors")
    result = frame.copy()
    numbers = result[ai4i.NUMERIC].apply(pd.to_numeric, errors="raise")
    if np.isinf(numbers).any().any():
        raise ValueError("Infinite AI4I predictors")
    result[ai4i.NUMERIC] = numbers
    result[DERIVED[0]] = numbers[ai4i.NUMERIC[1]] - numbers[ai4i.NUMERIC[0]]
    result[DERIVED[1]] = numbers[ai4i.NUMERIC[2]] * numbers[ai4i.NUMERIC[3]] * (2 * np.pi / 60)
    return result


def fit_training(train: pd.DataFrame) -> ColumnTransformer:
    numeric = make_pipeline(
        SimpleImputer(strategy="median", keep_empty_features=True), StandardScaler()
    )
    categorical = make_pipeline(
        SimpleImputer(strategy="most_frequent", keep_empty_features=True),
        OneHotEncoder(handle_unknown="ignore", sparse_output=False),
    )
    transform = ColumnTransformer(
        [
            ("numeric", numeric, [*ai4i.NUMERIC, *DERIVED]),
            ("type", categorical, ["Type"]),
        ]
    )
    return transform.fit(predictors(train))
