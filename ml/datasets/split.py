"""Deterministic sample assignment with source and group integrity checks."""

import hashlib
import json
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd
from ml.datasets import ai4i, hydraulic, visual
from ml.datasets.registry import data_root, write_json
from ml.features.sensors import features
from ml.preprocessing.images import batches
from ml.preprocessing.tabular import fit_training, predictors

SPLITS = "train", "validation", "test"


@dataclass(frozen=True)
class Assignment:
    identifier: str
    split: str
    group: str
    labels: dict[str, str]
    digest: str | None = None


def audit(items: Iterable[Assignment]) -> None:
    identifiers = set()
    groups = {}
    hashes = {}
    for item in items:
        if not item.identifier or item.identifier in identifiers or item.split not in SPLITS:
            raise ValueError("Duplicate or invalid assignment")
        identifiers.add(item.identifier)
        if not item.group or groups.setdefault(item.group, item.split) != item.split:
            raise ValueError("Group crosses splits")
        if item.digest and hashes.setdefault(item.digest, item.split) != item.split:
            raise ValueError("Identical content crosses splits")


def chronological(labels: pd.DataFrame) -> list[Assignment]:
    count = len(labels)
    train_end, validation_end = count * 3 // 5, count * 4 // 5
    if not (0 < train_end < validation_end < count):
        raise ValueError("Insufficient records for chronological splits")
    items = [
        Assignment(
            str(identifier),
            SPLITS[int(index >= train_end) + int(index >= validation_end)],
            str(identifier),
            {key: str(value) for key, value in row.items()},
        )
        for index, (identifier, row) in enumerate(labels.iterrows())
    ]
    audit(items)
    return items


def grouped(groups: Iterable[str], seed: int) -> dict[str, str]:
    unique = sorted(set(groups))
    np.random.default_rng(seed).shuffle(unique)
    frame = pd.DataFrame(index=unique)
    return {item.identifier: item.split for item in chronological(frame)}


def official(samples: list[visual.Sample], seed: int) -> list[Assignment]:
    training = sorted({item.digest for item in samples if item.split == "train"})
    if len(training) < 2:
        raise ValueError("At least two distinct official training images are required")
    np.random.default_rng(seed).shuffle(training)
    validation = set(training[: max(1, len(training) // 5)])
    items = [
        Assignment(
            sample.identifier,
            "test"
            if sample.split == "test"
            else ("validation" if sample.digest in validation else "train"),
            sample.digest,
            {"category": sample.category, "defect": sample.defect},
            sample.digest,
        )
        for sample in samples
    ]
    audit(items)
    return items


def split_manifest(items: list[Assignment], manifest: dict, strategy: str, seed: int) -> dict:
    audit(items)
    rows = [asdict(item) for item in items]
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode())
    counts = {split: Counter() for split in SPLITS}
    for item in items:
        counts[item.split].update(f"{key}={value}" for key, value in item.labels.items())
    return {
        "id": manifest["id"],
        "version": manifest["version"],
        "source_sha256": manifest["sha256"],
        "split_sha256": digest.hexdigest(),
        "strategy": strategy,
        "seed": seed,
        "counts": dict(Counter(item.split for item in items)),
        "class_distribution": counts,
        "assignments": rows,
    }


def run(identifier: str, *, seed: int = 42) -> dict:
    root = data_root()
    manifest_path = root / "reports" / f"{identifier}.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["validation"] != "passed":
        raise ValueError(f"Validate {identifier} before processing")
    manifest["processing"] = "pending"
    write_json(manifest_path, manifest)
    source = root / "raw" / identifier
    output = root / "processed" / identifier
    output.mkdir(parents=True, exist_ok=True)
    strategy = "chronological 60/20/20 by publisher identifier"
    if identifier == "hydraulic":
        labels = hydraulic.load_labels(source)
        items = chronological(labels)
        parts = []
        for channel in hydraulic.CHANNELS.keys() - {"CE", "CP", "SE"}:
            values = hydraulic.load_channel(source, channel, len(labels))
            parts.append(features(hydraulic.HydraulicCycles(labels, {channel: values})))
            del values
        signals = pd.concat(sorted(parts, key=lambda table: table.columns[0]), axis=1)
        for split in SPLITS:
            ids = [int(item.identifier) for item in items if item.split == split]
            signals.loc[ids].to_csv(output / f"{split}-features.csv")
            labels.loc[ids].to_csv(output / f"{split}-labels.csv")
    elif identifier == "ai4i":
        frame = ai4i.load(source).sort_index()
        predictors_raw, targets = ai4i.separate(frame)
        items = chronological(targets.to_frame())
        train_ids = [int(item.identifier) for item in items if item.split == "train"]
        transform = fit_training(predictors_raw.loc[train_ids])
        for split in SPLITS:
            ids = [int(item.identifier) for item in items if item.split == split]
            vectors = transform.transform(predictors(predictors_raw.loc[ids]))
            pd.DataFrame(
                vectors, index=pd.Index(ids, name="UDI"), columns=transform.get_feature_names_out()
            ).to_csv(output / f"{split}-features.csv")
            targets.loc[ids].to_csv(output / f"{split}-labels.csv")
    elif identifier == "mvtec":
        strategy = "official test with content-grouped training validation holdout"
        samples = visual.load(source)
        items = official(samples, seed)
        assignments = {item.identifier: item.split for item in items}
        for partition in SPLITS:
            selected = [sample for sample in samples if assignments[sample.identifier] == partition]
            folder = output / partition
            folder.mkdir(exist_ok=True)
            for index, batch in enumerate(batches(selected, assignments, 8, seed=seed)):
                payload = {
                    "ids": np.asarray([sample.identifier for sample, _, _ in batch]),
                    "images": np.stack([image for _, image, _ in batch]),
                }
                payload.update(
                    {
                        f"mask_{position}": mask
                        for position, (_, _, mask) in enumerate(batch)
                        if mask is not None
                    }
                )
                np.savez_compressed(folder / f"batch-{index:04d}.npz", **payload)
    else:
        raise ValueError("Dataset currently has no preprocessing workflow")
    result = split_manifest(items, manifest, strategy, seed)
    write_json(output / "split.json", result)
    manifest["processing"] = "complete"
    manifest["split_counts"] = result["counts"]
    manifest["split_sha256"] = result["split_sha256"]
    write_json(manifest_path, manifest)
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=["hydraulic", "ai4i", "mvtec"])
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(run(args.dataset, seed=args.seed)["counts"])
