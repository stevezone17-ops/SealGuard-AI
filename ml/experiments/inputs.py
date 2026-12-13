"""Load verified ordered partitions for experiment runner commands."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from ml.datasets import ai4i, hydraulic
from ml.datasets.acquisition import sha256
from ml.datasets.registry import data_root
from ml.experiments.config import TARGETS, fingerprint

SENSOR_STATS = (
    "mean",
    "std",
    "min",
    "max",
    "p05",
    "median",
    "p95",
    "rms",
    "peak_to_peak",
    "skew",
    "excess_kurtosis",
    "signal_energy",
    "slope_per_second",
)
HYDRAULIC_FEATURES = sorted(
    {
        f"{name}_{feature}"
        for name, (rate, _) in hydraulic.CHANNELS.items()
        if name not in {"CE", "CP", "SE"}
        for feature in (*SENSOR_STATS, *(["dominant_hz"] if rate > 1 else []))
    }
)


def verified_source(dataset: str, root: Path) -> tuple[Path, dict]:
    directory = root / "processed" / dataset
    manifest = json.loads((root / "reports" / f"{dataset}.json").read_text(encoding="utf-8"))
    split = json.loads((directory / "split.json").read_text(encoding="utf-8"))
    if (
        manifest.get("processing") != "complete"
        or manifest.get("validation") != "passed"
        or manifest["id"] != split["id"]
        or manifest["id"] != dataset
        or manifest["version"] != split["version"]
        or not manifest["sha256"]
        or manifest["sha256"] != split["source_sha256"]
        or manifest["split_sha256"] != split["split_sha256"]
        or fingerprint(split["assignments"]) != split["split_sha256"]
    ):
        raise ValueError("Missing or inconsistent dataset provenance")
    raw = root / "raw" / dataset
    for name, digest in {"source.zip": manifest["sha256"], **manifest["files"]}.items():
        if Path(name).name != name or sha256(raw / name) != digest:
            raise ValueError("Raw dataset checksum mismatch")
    return directory, split


def read_partition(
    dataset: str,
    target: str,
    partition: str,
    *,
    held_out: bool = False,
) -> tuple[pd.DataFrame, pd.Series]:
    if target not in TARGETS.get(dataset, ()):
        raise ValueError("Unsupported target")
    if partition not in {"train", "validation"} and not (held_out and partition == "test"):
        raise ValueError("Held-out access requires an explicit final evaluation")
    root = data_root()
    directory, split = verified_source(dataset, root)
    rows = [row for row in split["assignments"] if row["split"] == partition]
    ids = pd.Index([int(row["identifier"]) for row in rows])
    labels = pd.read_csv(directory / f"{partition}-labels.csv", index_col=0)[target]
    if (
        not ids.equals(labels.index)
        or not ids.is_unique
        or not ids.is_monotonic_increasing
        or not labels.astype(str).tolist() == [row["labels"][target] for row in rows]
    ):
        raise ValueError("Labels differ from immutable split assignments")
    if dataset == "ai4i":
        raw = ai4i.load(root / "raw" / "ai4i").loc[ids]
        if not raw[target].equals(labels):
            raise ValueError("AI4I processed labels differ from publisher source")
        features, _ = ai4i.separate(raw)
    else:
        features = pd.read_csv(directory / f"{partition}-features.csv", index_col=0)
        if sorted(features.columns) != HYDRAULIC_FEATURES or not np.isfinite(features).all().all():
            raise ValueError("Unexpected or nonfinite hydraulic features")
    if not features.index.equals(ids):
        raise ValueError("Feature identifiers differ from immutable split assignments")
    return features, labels
