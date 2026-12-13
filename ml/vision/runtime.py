"""Runtime configuration for local visual experiments."""

import json
import os
import random
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import psutil
import torch


@dataclass(frozen=True)
class VisionConfig:
    resolution: int = 224
    batch_size: int = 4
    seed: int = 42
    device: str = "auto"

    def __post_init__(self):
        if self.resolution < 16 or self.batch_size < 1:
            raise ValueError("Invalid resolution or batch size")
        if self.device not in {"auto", "cpu", "cuda"}:
            raise ValueError("Unsupported device")

    def initialize(self):
        random.seed(self.seed)
        np.random.seed(self.seed)
        torch.manual_seed(self.seed)
        if self.device == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA requested but unavailable")
        if self.device == "auto":
            return torch.device("cuda" if torch.cuda.is_available() else "cpu")
        return torch.device(self.device)


def save_checkpoint(path: Path, model: torch.nn.Module):
    """Atomically publish a state dictionary from a local training run."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
    try:
        torch.save(model.state_dict(), temporary)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def report_epoch(epoch: int, loss: float, started: float, device: torch.device):
    """Emit one machine-readable training progress record."""
    record = {
        "epoch": epoch,
        "loss": loss,
        "elapsed_seconds": time.monotonic() - started,
        "process_rss_bytes": psutil.Process().memory_info().rss,
        "gpu_peak_bytes": torch.cuda.max_memory_allocated(device) if device.type == "cuda" else 0,
    }
    print(json.dumps(record, allow_nan=False), flush=True)
