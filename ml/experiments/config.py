"""Versioned experiment definitions and local reproducibility evidence."""

import hashlib
import json
import platform
from dataclasses import asdict, dataclass
from importlib.metadata import version
from pathlib import Path

from ml.datasets.registry import data_root, write_json

TARGETS = {
    "ai4i": ("Machine failure",),
    "hydraulic": ("cooler", "valve", "pump_leakage", "accumulator"),
}


def fingerprint(payload: object) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode()).hexdigest()


@dataclass(frozen=True)
class Experiment:
    dataset: str
    target: str
    family: str
    seed: int = 42

    def __post_init__(self) -> None:
        if self.target not in TARGETS.get(self.dataset, ()) or not self.family.isidentifier():
            raise ValueError("Invalid experiment dataset, target or family")
        if not 0 <= self.seed < 2**32:
            raise ValueError("Seed must be an unsigned 32-bit integer")

    def describe(
        self,
        *,
        parameters: dict,
        feature_names: list[str],
        metrics: list[str],
        preprocessing: str,
    ) -> dict:
        root = data_root()
        manifest = json.loads((root / "reports" / f"{self.dataset}.json").read_text())
        split = json.loads((root / "processed" / self.dataset / "split.json").read_text())
        if (
            manifest["acquisition"] != "acquired"
            or manifest["validation"] != "passed"
            or manifest["processing"] != "complete"
            or split["source_sha256"] != manifest["sha256"]
            or split["split_sha256"] != manifest["split_sha256"]
            or fingerprint(split["assignments"]) != split["split_sha256"]
        ):
            raise ValueError("The source, split and readiness manifests do not agree")
        payload = {
            **asdict(self),
            "dataset_version": manifest["version"],
            "source_sha256": manifest["sha256"],
            "split_sha256": split["split_sha256"],
            "parameters": parameters,
            "features": feature_names,
            "preprocessing": preprocessing,
            "metrics": metrics,
            "environment": {
                "platform": platform.platform(),
                "python": platform.python_version(),
                **{package: version(package) for package in ("numpy", "pandas", "scikit-learn")},
            },
        }
        return {**payload, "experiment_id": fingerprint(payload)}


def record(metadata: dict, results: dict) -> Path:
    identifier = metadata["experiment_id"]
    if len(identifier) != 64 or any(char not in "0123456789abcdef" for char in identifier):
        raise ValueError("Invalid experiment identifier")
    relative = Path("experiments") / identifier / "report.json"
    path = data_root() / "reports" / relative
    write_json(path, {"experiment": metadata, "results": results, "report": relative.as_posix()})
    return path
