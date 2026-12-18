"""Conservative tracked-file credential-pattern scan. Reports locations, never matching values."""

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "private-key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "github-token": re.compile(
        rb"(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})"
    ),
    "aws-access-key": re.compile(rb"(?:AKIA|ASIA)[A-Z0-9]{16}"),
}


def findings(content):
    return [
        {"rule": name, "line": content.count(b"\n", 0, match.start()) + 1}
        for name, pattern in PATTERNS.items()
        for match in pattern.finditer(content)
    ]


def main():
    paths = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True
    ).stdout.split(b"\0")
    hits, scanned = [], 0
    for raw in paths:
        if not raw:
            continue
        path = raw.decode("utf-8")
        contents = (ROOT / path).read_bytes()
        if b"\0" in contents or len(contents) > 2_000_000:
            continue
        scanned += 1
        hits.extend({"path": path, **item} for item in findings(contents))
    report = {
        "files_scanned": scanned,
        "findings": hits,
        "scope": "tracked working-tree text <=2MB, three credential families; not full Git history or entropy scanning",
    }
    print(json.dumps(report, indent=2))
    return int(bool(hits))


if __name__ == "__main__":
    raise SystemExit(main())
