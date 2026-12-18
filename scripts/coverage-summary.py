"""Separate instrumented test files from production coverage without hiding source modules."""

import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
raw = json.loads((root / "data/phase9-security/coverage-final.json").read_text())
groups = {
    key: {
        "statements": 0,
        "covered_statements": 0,
        "branches": 0,
        "covered_branches": 0,
    }
    for key in ("backend", "ml", "instrumented_tests")
}
for name, evidence in raw["files"].items():
    normalized = name.replace("\\", "/")
    group = (
        "instrumented_tests" if "/tests/" in normalized else normalized.split("/")[0]
    )
    totals = groups[group]
    summary = evidence["summary"]
    for target, source in (
        ("statements", "num_statements"),
        ("covered_statements", "covered_lines"),
        ("branches", "num_branches"),
        ("covered_branches", "covered_branches"),
    ):
        totals[target] += summary[source]
groups["production"] = {
    key: groups["backend"][key] + groups["ml"][key] for key in groups["backend"]
}
for totals in groups.values():
    totals["statement_percent"] = (
        100 * totals["covered_statements"] / totals["statements"]
    )
    totals["branch_percent"] = 100 * totals["covered_branches"] / totals["branches"]
output = root / "data/phase9-security/coverage-production-summary.json"
output.write_text(json.dumps(groups, indent=2), encoding="utf-8")
print(json.dumps(groups, indent=2))
