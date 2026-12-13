"""Normal-only development partitions and metadata-preserving batches."""

import hashlib

import numpy as np
import torch
from ml.preprocessing.images import ImageConfig, prepare
from torch.utils.data import DataLoader, Dataset


def partitions(samples, seed=42):
    if len({s.digest for s in samples}) != len(samples):
        raise ValueError("Duplicate image content")
    normals = [s for s in samples if s.split == "train"]
    if len(normals) < 2 or any(s.defect != "good" for s in normals):
        raise ValueError("Independent normal training and validation images required")
    normals.sort(key=lambda s: hashlib.sha256(f"{seed}/{s.identifier}".encode()).digest())
    boundary = max(1, len(normals) // 5)
    return {
        "validation": normals[:boundary],
        "train": normals[boundary:],
        "test": [s for s in samples if s.split == "test"],
    }


class VisualDataset(Dataset):
    def __init__(self, samples, split, resolution=224, seed=42):
        self.samples = samples
        self.split = split
        self.seed = seed
        self.config = ImageConfig(size=(resolution, resolution), horizontal_flip=split == "train")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        sample = self.samples[index]
        if self.split != "test" and (sample.split != "train" or sample.defect != "good"):
            raise ValueError("Development requires official normal training images")
        image, mask = prepare(sample, self.split, self.config, seed=self.seed + index)
        if mask is None:
            mask = np.zeros(image.shape[1:], dtype=bool)
        return {
            "image": torch.from_numpy(image.copy()),
            "mask": torch.from_numpy(mask != 0),
            "identifier": sample.identifier,
            "size": torch.tensor(sample.dimensions),
            "defect": sample.defect,
        }


def loader(dataset, batch_size=4):
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=dataset.split == "train",
        generator=torch.Generator().manual_seed(dataset.seed),
        num_workers=0,
    )
