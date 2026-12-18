"""Freeze a development artifact and evaluate once on the official partition."""

import argparse
import hashlib
import io
import json
import re
import time

import numpy as np
import torch
from matplotlib.figure import Figure
from ml.datasets.registry import data_root, write_json
from ml.datasets.visual import load
from ml.vision.autoencoder import Autoencoder
from ml.vision.cnn import OrientationCNN
from ml.vision.data import VisualDataset
from ml.vision.explain import explain
from ml.vision.features import FrozenFeatures, feature_distance
from ml.vision.localization import PixelHistogram, regions, restore
from ml.vision.patchcore import PatchCore
from ml.vision.quality import inspect_images
from PIL import Image
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    PrecisionRecallDisplay,
    RocCurveDisplay,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def directory(root, identifier):
    if not re.fullmatch(
        r"(cnn|autoencoder|features|patchcore)-(128|224|256)-([1-9]|1\d|20)", identifier
    ):
        raise ValueError("Unknown model ID")
    return root / "models/vision" / identifier


def load_frozen(path):
    card = json.loads((path / "frozen.json").read_text())
    contents = (path / "model.pt").read_bytes()
    if hashlib.sha256(contents).hexdigest() != card["artifact_sha256"]:
        raise ValueError("Artifact integrity failure")
    state = torch.load(io.BytesIO(contents), weights_only=True, map_location="cpu")
    family = card["family"]
    if family == "patchcore":
        model = PatchCore(FrozenFeatures(weights=None))
        model.bank = torch.empty_like(state["bank"])
    elif family == "features":
        model = FrozenFeatures(weights=None)
        model.register_buffer("reference", torch.empty_like(state["reference"]))
    else:
        model = Autoencoder() if family == "autoencoder" else OrientationCNN()
    model.load_state_dict(state)
    return model.eval(), card


@torch.inference_mode()
def predict(model, card, image):
    field = None
    if hasattr(model, "anomaly_map"):
        field = model.anomaly_map(image)[0]
        score = field.max() if card["family"] == "patchcore" else field.mean()
    elif card["family"] == "features":
        score = feature_distance(model.embedding(image), model.reference)[0]
    else:
        score = model.scores(image)[0]
    return float(score), field.numpy() if field is not None else None


def evaluate(root, identifier):
    path = directory(root, identifier)
    frozen = path / "frozen.json"
    if (path / "evaluation.json").exists():
        raise ValueError("Evaluation already recorded")
    if not frozen.exists():
        development = json.loads((path / "development.json").read_text())
        with frozen.open("x") as output:
            json.dump(dict(development, smoothing_sigma=0, domain="metal_nut"), output)
    model, card = load_frozen(path)
    source = root / "raw/mvtec"
    quality = inspect_images(source)
    if quality["status"] != "validated":
        raise ValueError("Image validation required")
    indexed = load(source)
    training = [(s.identifier, s.digest) for s in indexed if s.split == "train"]
    if hashlib.sha256(repr(training).encode()).hexdigest() != card["training_sha256"]:
        raise ValueError("Development image collection changed")
    samples = [s for s in indexed if s.split == "test"]
    resolution = card["config"]["resolution"]
    dataset = VisualDataset(samples, "test", resolution)
    scores, truth, latency = [], [], []
    pixels = PixelHistogram(card["pixel_threshold"])
    examples = set()
    for index, sample in enumerate(samples):
        image = dataset[index]["image"].unsqueeze(0)
        start = time.perf_counter()
        score, field = predict(model, card, image)
        latency.append(time.perf_counter() - start)
        truth.append(sample.defect != "good")
        scores.append(score)
        if field is not None:
            mapped = restore(field, sample.dimensions, resolution, card["smoothing_sigma"])
            mask = np.zeros(sample.dimensions[::-1], dtype=bool)
            if sample.mask:
                with Image.open(sample.mask) as target:
                    mask = np.asarray(target) != 0
            pixels.add(mask, mapped)
            if sample.defect not in examples:
                examples.add(sample.defect)
                with Image.open(sample.image) as original:
                    visualization = explain(
                        original, mapped, max(card["pixel_threshold"], 1e-8), card["family"]
                    )
                visualization["heatmap"].save(path / f"{sample.defect}-heatmap.png")
                region, _ = regions(mapped, card["pixel_threshold"])
                Image.fromarray(region).save(path / f"{sample.defect}-mask.png")
    decisions = np.asarray(scores) > card["threshold"]
    tn, fp, fn, tp = confusion_matrix(truth, decisions, labels=[False, True]).ravel()
    result = {
        "id": identifier,
        "artifact_sha256": card["artifact_sha256"],
        "dataset_sha256": quality["sha256"],
        "license": "CC BY-NC-SA 4.0",
        "image_auroc": roc_auc_score(truth, scores),
        "image_ap": average_precision_score(truth, scores),
        "precision": precision_score(truth, decisions, zero_division=0),
        "recall": recall_score(truth, decisions),
        "f1": f1_score(truth, decisions),
        "fpr": fp / (fp + tn),
        "fnr": fn / (fn + tp),
        "median_seconds": float(np.median(latency)),
        "records": len(samples),
        "by_category": {
            label: float(
                np.mean([decisions[i] for i, s in enumerate(samples) if s.defect == label])
            )
            for label in sorted({s.defect for s in samples})
        },
    }
    if examples:
        result.update(pixels.metrics())
    for name, display in (("roc", RocCurveDisplay), ("precision-recall", PrecisionRecallDisplay)):
        figure = Figure()
        display.from_predictions(truth, scores, ax=figure.subplots())
        figure.savefig(path / f"{name}.png")
    figure = Figure()
    ConfusionMatrixDisplay.from_predictions(truth, decisions, ax=figure.subplots())
    figure.savefig(path / "confusion.png")
    figure = Figure()
    axes = figure.subplots()
    for label in (False, True):
        axes.hist(
            np.asarray(scores)[np.asarray(truth) == label],
            alpha=0.6,
            label="Anomaly" if label else "Normal",
        )
    axes.legend()
    axes.set_xlabel("Anomaly score")
    figure.savefig(path / "scores.png")
    write_json(
        path / "errors.json",
        [s.identifier for i, s in enumerate(samples) if decisions[i] != truth[i]],
    )
    write_json(path / "evaluation.json", result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("identifier")
    identifier = parser.parse_args().identifier
    root = data_root()
    if not (directory(root, identifier) / "frozen.json").is_file():
        parser.error("Freeze the configuration with python -m ml.vision.freeze first")
    print(evaluate(root, identifier))
