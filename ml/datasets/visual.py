"""Index a locally imported MVTec category without changing official splits."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from ml.datasets.acquisition import sha256
from ml.datasets.registry import data_root, datasets, write_json
from PIL import Image

CATEGORIES = ("metal_nut",)


@dataclass(frozen=True)
class Sample:
    identifier: str
    category: str
    split: str
    defect: str
    image: Path
    mask: Path | None
    dimensions: tuple[int, int]
    channels: int
    digest: str


def image_info(path: Path) -> tuple[tuple[int, int], int]:
    with Image.open(path) as image:
        if image.format != "PNG":
            raise ValueError(f"Expected PNG: {path.name}")
        image.load()
        return image.size, len(image.getbands())


def load(directory: Path, categories: tuple[str, ...] = CATEGORIES) -> list[Sample]:
    samples = []
    for category in categories:
        base = directory / category
        masks = set()
        for split in ("train", "test"):
            paths = sorted((base / split).glob("*/*.png"))
            if not paths:
                raise ValueError(f"No images for {category}/{split}")
            for path in paths:
                defect = path.parent.name
                size, channels = image_info(path)
                if channels not in {1, 3} or (split == "train" and defect != "good"):
                    raise ValueError(f"Invalid image channels or training label: {path.name}")
                mask = None
                if defect != "good":
                    mask = base / "ground_truth" / defect / f"{path.stem}_mask.png"
                    if not mask.is_file() or image_info(mask) != (size, 1):
                        raise ValueError(f"Missing or misaligned mask: {path.name}")
                    masks.add(mask)
                samples.append(
                    Sample(
                        path.relative_to(directory).as_posix(),
                        category,
                        split,
                        defect,
                        path,
                        mask,
                        size,
                        channels,
                        sha256(path),
                    )
                )
        if masks != set((base / "ground_truth").glob("*/*.png")):
            raise ValueError(f"Unmatched masks for {category}")
    return samples


def index_digest(samples: list[Sample]) -> str:
    digest = hashlib.sha256()
    for sample in samples:
        mask_digest = sha256(sample.mask) if sample.mask else "-"
        digest.update(f"{sample.identifier}\t{sample.digest}\t{mask_digest}\n".encode())
    return digest.hexdigest()


def import_local() -> dict:
    root = data_root()
    samples = load(root / "raw" / "mvtec")
    spec = datasets()["mvtec"]
    manifest = {
        "id": "mvtec",
        "version": spec["version"],
        "source": spec["source"],
        "license": spec["license"],
        "acquisition": "acquired",
        "validation": "pending",
        "processing": "pending",
        "records": len(samples),
        "sha256": index_digest(samples),
        "categories": list(CATEGORIES),
        "integrity_scope": "image and mask index",
    }
    write_json(root / "reports" / "mvtec.json", manifest)
    return manifest


if __name__ == "__main__":
    print(import_local())
