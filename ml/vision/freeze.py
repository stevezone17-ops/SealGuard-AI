"""Freeze development configuration and verify the checkpoint before evaluation."""

import argparse
import json

from ml.datasets.acquisition import sha256
from ml.datasets.registry import data_root
from ml.vision.evaluate import directory


def freeze(root, identifier):
    path = directory(root, identifier)
    development = json.loads((path / "development.json").read_text())
    if sha256(path / "model.pt") != development["artifact_sha256"]:
        raise ValueError("Development checkpoint has changed")
    with (path / "frozen.json").open("x", encoding="utf-8") as output:
        json.dump(dict(development, smoothing_sigma=0, domain="metal_nut"), output, indent=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("identifier")
    freeze(data_root(), parser.parse_args().identifier)
