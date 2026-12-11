"""Per-cycle statistics computed at each channel's native sampling rate."""

import numpy as np
import pandas as pd
from ml.datasets.hydraulic import CHANNELS, HydraulicCycles


def channel_features(values: np.ndarray, hz: int) -> dict[str, np.ndarray]:
    if values.ndim != 2 or values.shape[1] < 3 or hz <= 0 or not np.isfinite(values).all():
        raise ValueError("Expected finite cycle-by-sample data and a positive sample rate")
    time = np.arange(values.shape[1]) / hz
    time -= time.mean()
    mean = values.mean(axis=1)
    centered = values - mean[:, None]
    sd = centered.std(axis=1)
    standardized = np.divide(
        centered, sd[:, None], out=np.zeros_like(centered), where=sd[:, None] > 0
    )
    power = np.square(values).sum(axis=1)
    quantiles = np.quantile(values, [0.05, 0.5, 0.95], axis=1)
    result = {
        "mean": mean,
        "std": sd,
        "min": values.min(axis=1),
        "max": values.max(axis=1),
        "p05": quantiles[0],
        "median": quantiles[1],
        "p95": quantiles[2],
        "rms": np.sqrt(power / values.shape[1]),
        "peak_to_peak": np.ptp(values, axis=1),
        "skew": (standardized**3).mean(axis=1),
        "excess_kurtosis": np.where(sd > 0, (standardized**4).mean(axis=1) - 3, 0),
        "signal_energy": power / hz,
        "slope_per_second": centered @ time / (time @ time),
    }
    if hz > 1:
        spectrum = np.abs(np.fft.rfft(centered, axis=1))[:, 1:]
        bins = np.fft.rfftfreq(values.shape[1], d=1 / hz)[1:]
        result["dominant_hz"] = np.where(sd > 0, bins[spectrum.argmax(axis=1)], 0)
    return result


def features(cycles: HydraulicCycles, *, include_derived: bool = False) -> pd.DataFrame:
    columns = {}
    for name, signal in cycles.signals.items():
        if name in {"CE", "CP", "SE"} and not include_derived:
            continue
        hz, _ = CHANNELS[name]
        if len(signal) != len(cycles.labels):
            raise ValueError(f"Misaligned channel: {name}")
        blocks = [
            channel_features(signal[start : start + 32], hz) for start in range(0, len(signal), 32)
        ]
        columns.update(
            {
                f"{name}_{feature}": np.concatenate([block[feature] for block in blocks])
                for feature in blocks[0]
            }
        )
    return pd.DataFrame(columns, index=cycles.labels.index)


def sequences(cycles: HydraulicCycles) -> dict[int, tuple[list[str], np.ndarray]]:
    """Return cycle × sample × channel arrays separately for each rate."""
    result = {}
    for hz in sorted({CHANNELS[name][0] for name in cycles.signals}):
        names = [name for name in cycles.signals if CHANNELS[name][0] == hz]
        result[hz] = (names, np.stack([cycles.signals[name] for name in names], axis=-1))
    return result
