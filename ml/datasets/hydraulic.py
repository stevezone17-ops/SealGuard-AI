"""UCI 447 cycle-aligned hydraulic signals."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from ml.datasets.acquisition import acquire_zip

URL = (
    "https://archive.ics.uci.edu/static/public/447/"
    "condition%2Bmonitoring%2Bof%2Bhydraulic%2Bsystems.zip"
)
CHANNELS = {
    **{f"PS{i}": (100, "bar") for i in range(1, 7)},
    "EPS1": (100, "W"),
    "FS1": (10, "L/min"),
    "FS2": (10, "L/min"),
    **{f"TS{i}": (1, "°C") for i in range(1, 5)},
    "VS1": (1, "mm/s"),
    "CE": (1, "%"),
    "CP": (1, "kW"),
    "SE": (1, "%"),
}
LABELS = {
    "cooler": {3, 20, 100},
    "valve": {73, 80, 90, 100},
    "pump_leakage": {0, 1, 2},
    "accumulator": {90, 100, 115, 130},
    "unstable": {0, 1},
}


@dataclass
class HydraulicCycles:
    labels: pd.DataFrame
    signals: dict[str, np.ndarray]


def load_labels(directory: Path, *, expected_cycles: int = 2205) -> pd.DataFrame:
    labels = pd.read_csv(directory / "profile.txt", sep="\t", header=None)
    if labels.shape != (expected_cycles, len(LABELS)):
        raise ValueError(f"Invalid profile dimensions: {labels.shape}")
    labels.columns = list(LABELS)
    labels.index = pd.RangeIndex(1, len(labels) + 1, name="cycle_id")
    for name, allowed in LABELS.items():
        if not labels[name].isin(allowed).all():
            raise ValueError(f"Invalid {name} labels")
    return labels


def load_channel(directory: Path, channel: str, count: int) -> np.ndarray:
    width = CHANNELS[channel][0] * 60
    values = np.empty((count, width))
    with (directory / f"{channel}.txt").open(encoding="ascii") as stream:
        rows = 0
        for rows, line in enumerate(stream, start=1):
            cells = line.rstrip("\r\n").split("\t")
            if rows > count or len(cells) != width:
                raise ValueError(f"{channel} does not match the expected cycle grid")
            values[rows - 1] = [float(cell) if cell else np.nan for cell in cells]
        if rows != count:
            raise ValueError(f"{channel} does not match the expected cycle grid")
    return values


def load(directory: Path, *, expected_cycles: int = 2205) -> HydraulicCycles:
    labels = load_labels(directory, expected_cycles=expected_cycles)
    return HydraulicCycles(
        labels, {channel: load_channel(directory, channel, len(labels)) for channel in CHANNELS}
    )


def inspect(directory: Path) -> dict:
    labels = load_labels(directory)
    dimensions, missing = {}, {}
    for name in CHANNELS:
        values = load_channel(directory, name, len(labels))
        dimensions[name] = list(values.shape)
        missing[name] = int(np.isnan(values).sum())
        del values
    return {
        "records": len(labels),
        "dimensions": dimensions,
        "missing": missing,
        "label_counts": {
            name: {str(key): int(value) for key, value in column.value_counts().items()}
            for name, column in labels.items()
        },
    }


if __name__ == "__main__":
    print(acquire_zip("hydraulic", URL, inspect))
