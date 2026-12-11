"""Provide public readiness from local manifests using an allowlisted response."""

import json
from pathlib import Path

from app.schemas.datasets import DatasetStatus, ManifestStatus

REPOSITORY = Path(__file__).resolve().parents[3]


def describe_datasets(data_root: Path) -> list[DatasetStatus]:
    catalog = REPOSITORY / "data" / "manifests" / "registry.json"
    rows = []
    for spec in json.loads(catalog.read_text(encoding="utf-8")):
        identifier = spec["id"]
        version = spec["version"]
        manifest_path = data_root / "reports" / f"{identifier}.json"
        state = ManifestStatus()
        try:
            metadata = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(metadata, dict) and (metadata.get("id"), metadata.get("version")) == (
                identifier,
                version,
            ):
                state = ManifestStatus.model_validate(metadata)
        except (ValueError, OSError):
            pass
        if state.acquisition != "acquired":
            state = ManifestStatus()
            readiness = "unavailable"
        elif state.validation == "failed":
            readiness = "failed"
        elif state.validation == "passed" and state.processing == "complete" and state.records:
            readiness = "ready"
        else:
            readiness = "pending"
        rows.append(
            DatasetStatus(
                **state.model_dump(),
                id=identifier,
                version=version,
                limitation=spec["limitation"],
                readiness=readiness,
            )
        )
    return rows
