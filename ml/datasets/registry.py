"""Publisher metadata and local artifact locations."""

import json
import os
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
REGISTRY = REPOSITORY / "data" / "manifests" / "registry.json"


def data_root() -> Path:
    """Use an operator-supplied directory or the ignored repository data area."""
    return Path(os.environ.get("SEALGUARD_DATA_ROOT", REPOSITORY / "data")).resolve()


def datasets() -> dict[str, dict[str, str | None]]:
    return {item["id"]: item for item in json.loads(REGISTRY.read_text(encoding="utf-8"))}


def write_json(path: Path, payload: object) -> None:
    from tempfile import NamedTemporaryFile

    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            json.dump(payload, temporary, indent=2, allow_nan=False)
            temporary.write("\n")
        except BaseException:
            temporary.close()
            temporary_path.unlink(missing_ok=True)
            raise
    try:
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)
