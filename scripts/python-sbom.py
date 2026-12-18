"""Flat CycloneDX inventory of the interpreter's installed distributions, without local paths."""

import json
import sys
from importlib.metadata import distributions
from pathlib import Path
from urllib.parse import quote

components = {}
for distribution in distributions():
    name = distribution.metadata.get("Name")
    if name:
        normalized = name.lower().replace("_", "-")
        key = (normalized, distribution.version)
        components[key] = {
            "type": "library",
            "name": normalized,
            "version": distribution.version,
            "purl": f"pkg:pypi/{quote(normalized)}@{quote(distribution.version)}",
        }
report = {
    "bomFormat": "CycloneDX",
    "specVersion": "1.5",
    "version": 1,
    "components": [components[key] for key in sorted(components)],
}
if len(sys.argv) != 2:
    raise SystemExit("Supply an ignored output JSON path")
Path(sys.argv[1]).write_text(json.dumps(report, indent=2), encoding="utf-8")
print(
    f"Recorded {len(components)} installed package versions; no environment values or paths."
)
