"""Dataset-level checks and machine-readable quality results."""

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from ml.datasets import ai4i, hydraulic, visual
from ml.datasets.acquisition import sha256
from ml.datasets.registry import data_root, datasets, write_json


@dataclass
class Quality:
    id: str
    version: str
    records: int = 0
    missing: dict[str, int] = field(default_factory=dict)
    duplicates: int = 0
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    invalid: set[int] = field(default_factory=set)

    def result(self) -> dict:
        report = asdict(self)
        del report["invalid"]
        return {
            **report,
            "validated_at": datetime.now(UTC).isoformat(),
            "status": "failed" if self.errors else "passed",
            "invalid_records": len(self.invalid),
            "valid_records": self.records - len(self.invalid) if not self.errors else None,
        }


def check_tabular(frame: pd.DataFrame, quality: Quality) -> None:
    quality.records = len(frame)
    quality.missing = {name: int(value) for name, value in frame.isna().sum().items()}
    duplicate = frame.duplicated(keep=False)
    quality.duplicates = int(duplicate.sum())
    quality.invalid.update(np.flatnonzero(duplicate | frame.isna().any(axis=1)).tolist())
    try:
        ai4i.validate(frame)
    except ValueError as error:
        quality.errors.append(str(error))
    if set(ai4i.MODES + [ai4i.TARGET]).issubset(frame):
        disagreements = int((frame[ai4i.MODES].any(axis=1) != frame[ai4i.TARGET]).sum())
        if disagreements:
            quality.warnings.append(f"{disagreements} aggregate and mode labels disagree")


def check_hydraulic(cycles: hydraulic.HydraulicCycles, quality: Quality) -> None:
    quality.records = len(cycles.labels)
    for name, matrix in cycles.signals.items():
        missing = 0
        constant = True
        jump = False
        for start in range(0, len(matrix), 32):
            block = matrix[start : start + 32]
            missing += int(np.isnan(block).sum())
            invalid = ~np.isfinite(block).all(axis=1)
            quality.invalid.update((start + np.flatnonzero(invalid)).tolist())
            valid = block[~invalid]
            if len(valid):
                constant &= bool((np.ptp(valid, axis=1) == 0).all())
                steps = np.abs(np.diff(valid, axis=1))
                typical = np.median(steps)
                jump |= bool(typical > 0 and steps.max() > 100 * typical)
            if invalid.any() and f"{name} has nonfinite samples" not in quality.errors:
                quality.errors.append(f"{name} has nonfinite samples")
        quality.missing[name] = missing
        if constant:
            quality.warnings.append(f"{name} is constant within every finite cycle")
        if jump:
            quality.warnings.append(f"{name} has jumps above 100 times a block median step")


def check_visual(samples: list[visual.Sample], quality: Quality) -> None:
    quality.records = len(samples)
    seen = {}
    for index, sample in enumerate(samples):
        if previous := seen.get(sample.digest):
            quality.duplicates += 1
            if previous[1] != sample.split:
                quality.errors.append("Identical image content crosses the official split")
                quality.invalid.update((index, previous[0]))
            else:
                quality.warnings.append("Identical image content within an official split")
        else:
            seen[sample.digest] = (index, sample.split)


def run(identifier: str, *, strict: bool = True) -> dict:
    root = data_root()
    directory = root / "raw" / identifier
    manifest_path = root / "reports" / f"{identifier}.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    quality = Quality(identifier, manifest["version"])
    try:
        if identifier != "mvtec" and manifest.get("sha256"):
            if sha256(directory / "source.zip") != manifest["sha256"]:
                raise ValueError("Source archive checksum mismatch")
        for name, digest in manifest.get("files", {}).items():
            if Path(name).name != name or sha256(directory / name) != digest:
                raise ValueError(f"Source checksum mismatch: {name}")
        if identifier == "ai4i":
            check_tabular(pd.read_csv(directory / "ai4i2020.csv"), quality)
        elif identifier == "hydraulic":
            labels = hydraulic.load_labels(directory)
            for channel in hydraulic.CHANNELS:
                matrix = hydraulic.load_channel(directory, channel, len(labels))
                check_hydraulic(hydraulic.HydraulicCycles(labels, {channel: matrix}), quality)
                del matrix
        else:
            samples = visual.load(directory)
            check_visual(samples, quality)
            if visual.index_digest(samples) != manifest.get("sha256"):
                raise ValueError("Image or mask index checksum mismatch")
    except (OSError, ValueError) as error:
        quality.errors.append(str(error))
    report = quality.result()
    write_json(root / "reports" / f"{identifier}-quality.json", report)
    manifest["validation"] = report["status"]
    if quality.errors:
        manifest["processing"] = "pending"
    write_json(manifest_path, manifest)
    if strict and quality.errors:
        raise ValueError(f"{identifier} quality checks failed")
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=[key for key in datasets() if key != "oring"])
    parser.add_argument("--warning-only", action="store_true")
    args = parser.parse_args()
    print(run(args.dataset, strict=not args.warning_only))
