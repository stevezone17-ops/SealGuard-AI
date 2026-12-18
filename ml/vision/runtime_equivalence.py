"""Check a frozen visual artifact across runtime upgrades without changing its configuration."""

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import numpy as np
from ml.vision.evaluate import load_frozen, predict
from PIL import Image, ImageOps
from torchvision.transforms.functional import to_tensor


def run(compare=False):
    root = Path(__file__).resolve().parents[2] / "data"
    folder = root / "models/vision/patchcore-128-5"
    model, card = load_frozen(folder)
    sample = sorted((root / "raw/mvtec/metal_nut/train/good").glob("*.png"))[0]
    with Image.open(sample) as image:
        tensor = to_tensor(
            ImageOps.pad(
                image.convert("RGB"), (card["config"]["resolution"],) * 2, Image.Resampling.BILINEAR
            )
        )[None]
    score, field = predict(model, card, tensor)
    arrays = {"score": np.asarray(score), "field": np.asarray(field)}
    output = root / "phase9-security"
    baseline = output / "visual-runtime-reference.npz"
    report = {
        "torch": version("torch"),
        "torchvision": version("torchvision"),
        "pillow": version("pillow"),
        "artifact_sha256": card["artifact_sha256"],
        "image_sha256": hashlib.sha256(sample.read_bytes()).hexdigest(),
        "scope": "one train/good timing/equivalence sample, not benchmark reevaluation",
    }
    if compare:
        with np.load(baseline, allow_pickle=False) as before:
            for key, actual in arrays.items():
                np.testing.assert_allclose(actual, before[key], rtol=1e-5, atol=1e-6)
                report[key + "_max_abs_difference"] = float(np.max(np.abs(actual - before[key])))
        report["equivalent"] = True
        name = "visual-runtime-comparison.json"
    else:
        if baseline.exists():
            raise FileExistsError("Preserve existing runtime reference")
        np.savez_compressed(baseline, **arrays)
        name = "visual-runtime-reference.json"
    (output / name).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true")
    run(parser.parse_args().compare)
