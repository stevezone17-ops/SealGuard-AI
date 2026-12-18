"""Read trusted local artifacts with fixed locations and digest verification."""

import hashlib
import io
import json
from functools import lru_cache
from pathlib import Path

import joblib
from ml.datasets.registry import data_root


def directory() -> Path:
    return data_root() / "models"


def inventory() -> dict:
    path = directory() / "registry.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


@lru_cache(maxsize=4)
def _deserialize(contents: bytes):
    # Cache only verified immutable bytes; callers must treat models as read-only.
    return joblib.load(io.BytesIO(contents))


def load_model(identifier: str, metadata: dict, *, root: Path | None = None, cache: bool = True):
    if not identifier.replace("-", "").isalnum():
        raise ValueError("Invalid model identifier")
    digest = metadata["artifact_sha256"]
    if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
        raise ValueError("Invalid model digest")
    path = (root or directory()) / f"{identifier}-{digest}.joblib"
    contents = path.read_bytes()
    if hashlib.sha256(contents).hexdigest() != digest:
        raise ValueError("Model artifact checksum mismatch")
    return _deserialize(contents) if cache else _deserialize.__wrapped__(contents)
