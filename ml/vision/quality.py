"""Validate local image content and report benchmark readiness."""

import json
from collections import Counter

import numpy as np
from ml.datasets.registry import data_root, write_json
from ml.datasets.visual import index_digest, load
from PIL import Image


def inspect_images(directory):
    if not (directory / "metal_nut").exists():
        return {"status": "unavailable", "records": None}
    samples = load(directory)
    digests = Counter(sample.digest for sample in samples)
    duplicates = sum(count - 1 for count in digests.values())
    bad_masks = []
    for sample in samples:
        if sample.mask:
            with Image.open(sample.mask) as image:
                values = set(np.unique(np.asarray(image)).tolist())
            if not values <= {0, 1, 255} or not values - {0}:
                bad_masks.append(sample.identifier)
    return {
        "status": "blocked" if duplicates or bad_masks else "validated",
        "records": len(samples),
        "sha256": index_digest(samples),
        "split_counts": dict(Counter(item.split for item in samples)),
        "defect_counts": dict(Counter(item.defect for item in samples)),
        "dimensions": sorted({item.dimensions for item in samples}),
        "channels": sorted({item.channels for item in samples}),
        "duplicate_files": duplicates,
        "invalid_masks": bad_masks,
    }


if __name__ == "__main__":
    root = data_root()
    report = inspect_images(root / "raw" / "mvtec")
    write_json(root / "reports" / "vision-quality.json", report)
    manifest_path = root / "reports" / "mvtec.json"
    if manifest_path.is_file() and report["status"] != "unavailable":
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("sha256") == report["sha256"]:
            manifest.update(
                version="ad-1",
                validation="passed" if report["status"] == "validated" else "failed",
                processing="complete" if report["status"] == "validated" else "pending",
            )
            write_json(manifest_path, manifest)
    print(report)
    raise SystemExit(0 if report["status"] == "validated" else 2)
