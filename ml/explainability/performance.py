"""Bounded real frozen-model computation measurements; no training/test partition access."""

import argparse
import json
import platform
import time
from pathlib import Path
from statistics import median

import psutil
from ml.experiments.inputs import read_partition
from ml.explainability.hydraulic import explain_hydraulic
from ml.explainability.tree import explain
from ml.inference.registry import inventory, load_model
from ml.vision.evaluate import load_frozen, predict
from ml.vision.explain import explain as visual_explain
from ml.vision.localization import restore
from PIL import Image, ImageOps
from torchvision.transforms.functional import to_tensor


def run(output_directory="phase8-acceptance"):
    root = Path(__file__).resolve().parents[2]
    data = root / "data"
    results = {}

    def measure(name, fn):
        fn()
        times = []
        for _ in range(20):
            tick = time.perf_counter()
            fn()
            times.append((time.perf_counter() - tick) * 1000)
        times.sort()
        results[name] = {
            "n": 20,
            "warmups": 1,
            "median_ms": median(times),
            "p95_ms": times[18],
            "scope": "computation only, includes preprocessing where applicable; no DB/network",
        }

    metadata = inventory()["ai4i"]
    model = load_model("ai4i", metadata)
    frame, _ = read_partition("ai4i", "Machine failure", "validation")
    frame = frame.iloc[:1]
    measure("ai4i_inference", lambda: model.predict_proba(frame))
    measure("ai4i_treeshap", lambda: explain(model, frame, metadata, "benchmark"))
    for identifier in ("hydraulic-valve", "hydraulic-pump-leakage"):
        entry = inventory()[identifier]
        hydraulic = load_model(identifier, entry)
        rows, _ = read_partition("hydraulic", entry["target"], "validation")
        rows = rows.iloc[:1]
        measure(
            identifier + "_explanation",
            lambda: explain_hydraulic(
                identifier, hydraulic, rows, entry, "benchmark", hydraulic.classes.tolist()[0]
            ),
        )
    folder = data / "models/vision/patchcore-128-5"
    vision, card = load_frozen(folder)
    path = next((data / "raw/mvtec/metal_nut/train/good").glob("*.png"))
    original = Image.open(path).convert("RGB")
    res = card["config"]["resolution"]
    tensor = to_tensor(ImageOps.pad(original, (res, res), Image.Resampling.BILINEAR))[None]
    measure("patchcore_scoring", lambda: predict(vision, card, tensor))
    _, field = predict(vision, card, tensor)
    mapped = restore(field, original.size, res, card["smoothing_sigma"])
    measure(
        "visual_explanation_mapping",
        lambda: visual_explain(
            original, mapped, max(card["pixel_threshold"], 1e-8), card["family"]
        ),
    )
    results["provenance"] = {
        "ai4i_digest": metadata["artifact_sha256"],
        "vision_digest": card["artifact_sha256"],
        "visual_sample": "metal_nut train/good; timing only, not tuning/evaluation",
        "platform": platform.platform(),
        "python": platform.python_version(),
        "cpu_count": psutil.cpu_count(),
        "rss_bytes": psutil.Process().memory_info().rss,
        "note": "RSS sampled at end, not peak",
    }
    output = data / output_directory
    output.mkdir(parents=True, exist_ok=True)
    (output / "computation-benchmark.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-directory", default="phase8-acceptance")
    run(parser.parse_args().output_directory)
