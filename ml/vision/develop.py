"""Bounded normal-only development runs. Official test images are never decoded here."""

import argparse
import hashlib
import time
from dataclasses import asdict
from pathlib import Path

import torch
from ml.datasets.acquisition import sha256
from ml.datasets.registry import data_root, write_json
from ml.datasets.visual import Sample, image_info
from ml.vision.autoencoder import Autoencoder, normal_threshold
from ml.vision.cnn import OrientationCNN
from ml.vision.data import VisualDataset, loader, partitions
from ml.vision.features import FrozenFeatures, feature_distance
from ml.vision.patchcore import PatchCore
from ml.vision.runtime import VisionConfig, save_checkpoint
from ml.vision.train import fit


def training_samples(root):
    samples = []
    for path in sorted((root / "raw/mvtec/metal_nut/train/good").glob("*.png")):
        size, channels = image_info(path)
        identifier = f"metal_nut/train/good/{path.name}"
        samples.append(
            Sample(
                identifier, "metal_nut", "train", "good", path, None, size, channels, sha256(path)
            )
        )
    return samples


def develop(root, family, resolution=128, epochs=5):
    if resolution not in {128, 224, 256} or not 1 <= epochs <= 20:
        raise ValueError("Resolution or epoch budget outside supported range")
    config = VisionConfig(resolution=resolution, device="auto")
    device = config.initialize()
    samples = training_samples(root)
    groups = partitions(samples)
    batches = {
        s: loader(VisualDataset(groups[s], s, resolution), config.batch_size)
        for s in ("train", "validation")
    }
    directory = root / "models/vision" / f"{family}-{resolution}-{epochs}"
    directory.mkdir(parents=True, exist_ok=False)
    path = directory / "model.pt"
    started = time.monotonic()
    history = []
    if family in {"cnn", "autoencoder"}:
        model = OrientationCNN() if family == "cnn" else Autoencoder()
        history = fit(model, batches["train"], batches["validation"], config, path, epochs)
    elif family == "patchcore":
        model = PatchCore(FrozenFeatures()).to(device)
        model.build(batches["train"])
    elif family == "features":
        model = FrozenFeatures().to(device)
        reference = torch.cat([model.embedding(b["image"].to(device)) for b in batches["train"]])
        model.register_buffer("reference", reference)
    else:
        raise ValueError("Unknown visual architecture")
    model.eval()
    save_checkpoint(path, model)
    values, pixel_maxima = [], []
    with torch.inference_mode():
        for batch in batches["validation"]:
            image = batch["image"].to(device)
            scores = (
                feature_distance(model.embedding(image), model.reference)
                if family == "features"
                else model.scores(image)
            )
            values.extend(scores.tolist())
            if hasattr(model, "anomaly_map"):
                pixel_maxima.extend(model.anomaly_map(image).amax((-2, -1)).tolist())
    assignment = [(s, item.identifier, item.digest) for s in batches for item in groups[s]]
    threshold = normal_threshold(values)
    result = {
        "family": family,
        "execution_device": str(device),
        "config": asdict(config),
        "epochs_budget": epochs,
        "split_sha256": hashlib.sha256(repr(assignment).encode()).hexdigest(),
        "artifact_sha256": sha256(path),
        "training_sha256": hashlib.sha256(
            repr([(s.identifier, s.digest) for s in samples]).encode()
        ).hexdigest(),
        "seconds": time.monotonic() - started,
        "bytes": path.stat().st_size,
        "threshold": threshold,
        "pixel_threshold": normal_threshold(pixel_maxima) if pixel_maxima else None,
        "validation_records": len(values),
        "validation_scores": values,
        "observed_false_alarm_rate": sum(v > threshold for v in values) / len(values),
        "target_false_alarm_rate": 0.05,
        "validation_history": history,
    }
    write_json(directory / "development.json", result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=("cnn", "autoencoder", "features", "patchcore"))
    parser.add_argument("--resolution", type=int, default=128)
    parser.add_argument("--epochs", type=int, default=5)
    args = parser.parse_args()
    print(develop(Path(data_root()), args.family, args.resolution, args.epochs))
