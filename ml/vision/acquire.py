"""Import a publisher-provided metal_nut tar archive into the local data tree."""

import argparse
import re
import shutil
import tarfile
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from ml.datasets.acquisition import sha256
from ml.datasets.registry import data_root, datasets, write_json
from ml.datasets.visual import index_digest, load


def import_archive(archive: Path, root: Path, expected: str | None = None):
    digest = sha256(archive)
    if expected and digest != expected.lower():
        raise ValueError("Archive digest differs from supplied checksum")
    destination = root / "raw" / "mvtec"
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / "metal_nut"
    if target.exists():
        raise FileExistsError("An existing metal_nut collection is present")
    with TemporaryDirectory(dir=destination) as staging:
        stage = Path(staging)
        size = 0
        with tarfile.open(archive, "r:*") as source:
            for member in source:
                parts = PurePosixPath(member.name).parts
                if "metal_nut" not in parts or not member.isfile():
                    continue
                relative = parts[parts.index("metal_nut") :]
                if len(relative) != 4 or relative[1] not in {"train", "test", "ground_truth"}:
                    continue
                category, name = relative[2:]
                if not re.fullmatch(r"[a-z_]+", category) or not re.fullmatch(
                    r"[0-9]+(?:_mask)?\.png", name
                ):
                    raise ValueError("Unexpected category or image name")
                size += member.size
                if member.size > 16_000_000 or size > 1_500_000_000:
                    raise ValueError("Category exceeds import limits")
                path = stage.joinpath(*relative)
                path.parent.mkdir(parents=True, exist_ok=True)
                with source.extractfile(member) as image, path.open("xb") as out:
                    shutil.copyfileobj(image, out)
        samples = load(stage)
        report = {
            "id": "mvtec",
            "version": datasets()["mvtec"]["version"],
            "categories": ["metal_nut"],
            "source": "https://www.mvtec.com/research-teaching/datasets/mvtec-ad",
            "license": "CC BY-NC-SA 4.0",
            "archive_sha256": digest,
            "sha256": index_digest(samples),
            "records": len(samples),
            "acquisition": "acquired",
            "validation": "pending",
            "processing": "pending",
        }
        (stage / "metal_nut").rename(target)
    write_json(root / "reports" / "mvtec.json", report)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256")
    args = parser.parse_args()
    print(import_archive(args.archive, data_root(), args.sha256))
