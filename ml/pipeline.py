"""Command-line entry point for the dataset workflow."""

import argparse
import json

from ml.analysis import explore
from ml.datasets import ai4i, hydraulic, split, visual
from ml.datasets.acquisition import acquire_zip
from ml.datasets.registry import data_root, datasets
from ml.validation import quality

PUBLIC = ("hydraulic", "ai4i", "mvtec")


def download(identifier: str) -> dict:
    if identifier == "mvtec":
        return visual.import_local()
    dataset = {"hydraulic": hydraulic, "ai4i": ai4i}[identifier]
    return acquire_zip(identifier, dataset.URL, dataset.inspect)


def status(identifier: str) -> dict:
    path = data_root() / "reports" / f"{identifier}.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "id": identifier,
        "version": datasets()[identifier]["version"],
        "acquisition": "unavailable",
        "validation": "pending",
        "processing": "pending",
        "records": None,
        "sha256": None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["download", "validate", "explore", "preprocess", "status", "run"]
    )
    parser.add_argument("datasets", nargs="*")
    args = parser.parse_args()
    defaults = tuple(datasets()) if args.action == "status" else PUBLIC[:2]
    selected = args.datasets or defaults
    for identifier in selected:
        if identifier not in (datasets() if args.action == "status" else PUBLIC):
            parser.error(f"Unsupported dataset for {args.action}: {identifier}")
        if args.action in {"download", "run"}:
            download(identifier)
        if args.action in {"validate", "run"}:
            quality.run(identifier)
        if args.action in {"explore", "run"}:
            explore.run(identifier)
        if args.action in {"preprocess", "run"}:
            split.run(identifier)
        result = status(identifier)
        print(
            json.dumps(
                {
                    key: result.get(key)
                    for key in (
                        "id",
                        "version",
                        "acquisition",
                        "validation",
                        "processing",
                        "records",
                        "split_counts",
                    )
                }
            )
        )


if __name__ == "__main__":
    main()
