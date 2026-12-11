"""Download and inspect publisher archives before making them available."""

import hashlib
import json
import shutil
import stat
import time
from collections.abc import Callable
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from urllib.request import HTTPRedirectHandler, build_opener
from zipfile import ZipFile

from ml.datasets.registry import data_root, datasets, write_json


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class HTTPSRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise ValueError("Publisher redirected outside HTTPS")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url: str, target: Path) -> None:
    if not url.startswith("https://"):
        raise ValueError("HTTPS is required")
    opener = build_opener(HTTPSRedirects)
    for attempt in range(3):
        try:
            with opener.open(url, timeout=60) as source, target.open("wb") as output:
                if not source.geturl().startswith("https://"):
                    raise ValueError("Publisher redirected outside HTTPS")
                total = source.headers.get("Content-Length")
                received = 0
                while block := source.read(1024 * 1024):
                    output.write(block)
                    received += len(block)
                    print(f"Downloaded {received}/{total or '?'} bytes", end="\r", flush=True)
                print()
                if total and received != int(total):
                    raise OSError("Incomplete download")
            return
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def extract_zip(archive: Path, destination: Path) -> None:
    with ZipFile(archive) as source:
        seen = set()
        for member in source.infolist():
            path = PurePosixPath(member.filename)
            if (
                path.is_absolute()
                or ".." in path.parts
                or "\\" in member.filename
                or ":" in member.filename
                or not path.parts
                or any(part.endswith((" ", ".")) for part in path.parts)
                or stat.S_ISLNK(member.external_attr >> 16)
                or str(path).casefold() in seen
            ):
                raise ValueError(f"Unsafe archive entry: {member.filename}")
            seen.add(str(path).casefold())
        destination.mkdir()
        if sum(item.file_size for item in source.infolist()) > shutil.disk_usage(destination).free:
            raise OSError("Insufficient disk space for archive")
        source.extractall(destination)


def acquire_zip(identifier: str, url: str, inspect: Callable[[Path], dict]) -> dict:
    root = data_root()
    spec = datasets()[identifier]
    destination = root / "raw" / identifier
    destination.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "reports" / f"{identifier}.json"
    if destination.is_dir() and manifest_path.is_file():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        if existing.get("version") != spec["version"] or existing.get("id") != identifier:
            raise ValueError("Existing source manifest does not match the registered version")
        return existing
    with TemporaryDirectory(dir=destination.parent) as directory:
        staging = Path(directory)
        if not destination.exists():
            archive = staging / "source.zip"
            download(url, archive)
            payload = staging / "payload"
            extract_zip(archive, payload)
            observations = inspect(payload)
            archive.rename(payload / "source.zip")
            payload.rename(destination)
        else:
            observations = inspect(destination)
        archive = destination / "source.zip"
        manifest = {
            **observations,
            "id": identifier,
            "version": spec["version"],
            "source": spec["source"],
            "download": url,
            "license": spec["license"],
            "acquisition": "acquired",
            "validation": "pending",
            "processing": "pending",
            "sha256": sha256(archive) if archive.is_file() else None,
            "files": {
                p.name: sha256(p)
                for p in sorted(destination.iterdir())
                if p.is_file() and p != archive
            },
        }
        write_json(manifest_path, manifest)
        return manifest
