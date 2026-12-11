"""Deterministic RGB and mask preprocessing with optional training augmentation."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass

import numpy as np
from ml.datasets.visual import Sample
from PIL import Image, ImageEnhance, ImageOps


@dataclass(frozen=True)
class ImageConfig:
    size: tuple[int, int] = (384, 384)
    preserve_aspect: bool = True
    rotation: float = 0
    brightness: float = 0
    contrast: float = 0
    horizontal_flip: bool = False
    vertical_flip: bool = False


def prepare(
    sample: Sample,
    split: str,
    config: ImageConfig = ImageConfig(),
    *,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray | None]:
    if split not in {"train", "validation", "test"}:
        raise ValueError("Unknown split")
    if (split == "test") != (sample.split == "test"):
        raise ValueError("Cannot reassign an official test image")
    if min(config.size) <= 0 or not (
        0 <= config.rotation <= 20 and 0 <= config.brightness <= 0.3 and 0 <= config.contrast <= 0.3
    ):
        raise ValueError("Invalid resize or augmentation settings")
    with Image.open(sample.image) as original:
        image = original.convert("RGB")
    mask = None
    if sample.mask:
        with Image.open(sample.mask) as original:
            if original.size != image.size or original.mode not in {"1", "L", "P"}:
                raise ValueError("Invalid mask geometry or channel mode")
            mask = Image.fromarray(np.asarray(original).astype(np.uint8))
    resize = ImageOps.pad if config.preserve_aspect else Image.Image.resize
    image = resize(image, config.size, Image.Resampling.BILINEAR)
    if mask is not None:
        mask = resize(mask, config.size, Image.Resampling.NEAREST)
    if split == "train":
        rng = np.random.default_rng(seed)
        angle = rng.uniform(-config.rotation, config.rotation)
        image = image.rotate(angle, Image.Resampling.BILINEAR)
        if mask is not None:
            mask = mask.rotate(angle, Image.Resampling.NEAREST)
        for enabled, flip in (
            (config.horizontal_flip, ImageOps.mirror),
            (config.vertical_flip, ImageOps.flip),
        ):
            if enabled and rng.random() < 0.5:
                image = flip(image)
                if mask is not None:
                    mask = flip(mask)
        image = ImageEnhance.Brightness(image).enhance(
            1 + rng.uniform(-config.brightness, config.brightness)
        )
        image = ImageEnhance.Contrast(image).enhance(
            1 + rng.uniform(-config.contrast, config.contrast)
        )
    tensor = np.asarray(image, dtype=np.float32).transpose(2, 0, 1) / 255.0
    return tensor, None if mask is None else np.asarray(mask)


def batches(
    samples: Sequence[Sample],
    assignments: dict[str, str],
    batch_size: int,
    config: ImageConfig = ImageConfig(),
    *,
    seed: int = 42,
) -> Iterator[list[tuple[Sample, np.ndarray, np.ndarray | None]]]:
    if batch_size < 1:
        raise ValueError("Batch size must be positive")
    rng = np.random.default_rng(seed)
    for start in range(0, len(samples), batch_size):
        yield [
            (
                sample,
                *prepare(
                    sample, assignments[sample.identifier], config, seed=int(rng.integers(2**32))
                ),
            )
            for sample in samples[start : start + batch_size]
        ]
