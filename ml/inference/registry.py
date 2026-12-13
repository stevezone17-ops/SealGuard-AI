"""Read trusted local artifacts with fixed locations and digest verification."""

import hashlib
import io
import json
from pathlib import Path

import joblib
from ml.datasets.registry import data_root


def directory() -> Path:
    return data_root() / "models"


def inventory() -> dict:
    path = directory() / "registry.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def load_model(identifier: str, metadata: dict, *, root: Path | None = None):
    if not identifier.replace("-", "").isalnum():
        raise ValueError("Invalid model identifier")
    digest = metadata["artifact_sha256"]
    if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
        raise ValueError("Invalid model digest")
    path = (root or directory()) / f"{identifier}-{digest}.joblib"
    contents = path.read_bytes()
    if hashlib.sha256(contents).hexdigest() != digest:
        raise ValueError("Model artifact checksum mismatch")
    return joblib.load(io.BytesIO(contents))
