"""AI4I source schema and leakage-safe feature contract."""

from pathlib import Path

import numpy as np
import pandas as pd
from ml.datasets.acquisition import acquire_zip

URL = (
    "https://archive.ics.uci.edu/static/public/601/"
    "ai4i%2B2020%2Bpredictive%2Bmaintenance%2Bdataset.zip"
)
NUMERIC = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
]
FEATURES = ["Type", *NUMERIC]
TARGET = "Machine failure"
MODES = ["TWF", "HDF", "PWF", "OSF", "RNF"]
COLUMNS = ["UDI", "Product ID", *FEATURES, TARGET, *MODES]


def validate(frame: pd.DataFrame, *, expected: int | None = 10000) -> None:
    if list(frame.columns) != COLUMNS or (expected is not None and len(frame) != expected):
        raise ValueError("Unexpected AI4I columns or row count")
    if frame.isna().any().any():
        raise ValueError("Missing AI4I values")
    if frame.duplicated().any() or not frame["UDI"].is_unique:
        raise ValueError("Duplicate AI4I records or identifiers")
    if not frame["Type"].isin(["L", "M", "H"]).all():
        raise ValueError("Invalid product type")
    if not frame["Product ID"].astype(str).str.fullmatch(r"[LMH]\d+").all():
        raise ValueError("Invalid product identifier")
    for name in ["UDI", *NUMERIC, TARGET, *MODES]:
        values = frame[name]
        if not pd.api.types.is_numeric_dtype(values) or not np.isfinite(values).all():
            raise ValueError(f"Invalid numeric values in {name}")
    integers = ["UDI", NUMERIC[2], NUMERIC[4], TARGET, *MODES]
    if (frame[integers] % 1 != 0).any().any():
        raise ValueError("Expected integral AI4I values")
    if (frame[NUMERIC] < 0).any().any():
        raise ValueError("Negative physical measurements")
    if not frame[[TARGET, *MODES]].isin([0, 1]).all().all():
        raise ValueError("Invalid binary failure labels")


def load(directory: Path) -> pd.DataFrame:
    frame = pd.read_csv(directory / "ai4i2020.csv")
    validate(frame)
    return frame.set_index("UDI", drop=False)


def separate(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    return frame.loc[:, FEATURES].copy(), frame[TARGET].copy()


def inspect(directory: Path) -> dict:
    frame = load(directory)
    return {
        "records": len(frame),
        "dimensions": list(frame.shape),
        "target_counts": {str(k): int(v) for k, v in frame[TARGET].value_counts().items()},
        "mode_disagreement": int((frame[MODES].any(axis=1) != frame[TARGET]).sum()),
    }


if __name__ == "__main__":
    print(acquire_zip("ai4i", URL, inspect))
