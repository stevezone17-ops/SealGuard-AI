"""Collect local, non-secret security evidence; never treat unavailable scans as clean."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scanner-python", default=sys.executable)
    args = parser.parse_args()
    output = ROOT / "data" / "phase9-security"
    output.mkdir(parents=True, exist_ok=True)
    npm = shutil.which("npm")
    commands = {
        "npm-audit": ([npm, "audit", "--json"], ROOT / "frontend"),
        "npm-sbom": ([npm, "sbom", "--sbom-format", "cyclonedx"], ROOT / "frontend"),
        "python-audit": (
            [
                args.scanner_python,
                "-m",
                "pip_audit",
                "-r",
                "backend/requirements.txt",
                "--no-deps",
                "--disable-pip",
                "--format",
                "json",
            ],
            ROOT,
        ),
        "python-static": (
            [
                args.scanner_python,
                "-m",
                "bandit",
                "-q",
                "-r",
                "backend/app",
                "ml",
                "simulation",
                "-f",
                "json",
            ],
            ROOT,
        ),
    }
    for name, manifest in (
        ("ml-base", "ml/requirements.txt"),
        ("ml", "ml/requirements-models.txt"),
        ("vision", "ml/requirements-vision.txt"),
    ):
        commands[f"{name}-audit"] = (
            [
                args.scanner_python,
                "-m",
                "pip_audit",
                "-r",
                manifest,
                "--no-deps",
                "--disable-pip",
                "--format",
                "json",
            ],
            ROOT,
        )
    evidence = {"recorded_at": datetime.now(UTC).isoformat(), "scans": {}}
    for name, (command, cwd) in commands.items():
        try:
            result = subprocess.run(
                command, cwd=cwd, capture_output=True, timeout=300, check=False
            )
            (output / f"{name}.json").write_bytes(result.stdout)
            (output / f"{name}.log").write_bytes(result.stderr)
            status = {
                "exit_code": result.returncode,
                "stdout_sha256": hashlib.sha256(result.stdout).hexdigest(),
            }
            try:
                json.loads(result.stdout)
                status["valid_json"] = True
            except (ValueError, UnicodeDecodeError):
                status["valid_json"] = False
        except (OSError, subprocess.TimeoutExpired, TypeError) as error:
            status = {"unavailable": type(error).__name__}
        evidence["scans"][name] = status
    manifests = [
        ROOT / "backend/requirements.txt",
        ROOT / "frontend/package-lock.json",
        *sorted((ROOT / "ml").glob("requirements*.txt")),
    ]
    evidence["manifests"] = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in manifests
    }
    (output / "inventory.json").write_text(
        json.dumps(evidence, indent=2), encoding="utf-8"
    )
    print(json.dumps(evidence, indent=2))
    return int(
        any(
            s.get("exit_code") != 0 or not s.get("valid_json")
            for s in evidence["scans"].values()
        )
    )


if __name__ == "__main__":
    raise SystemExit(main())
