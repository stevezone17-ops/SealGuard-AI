"""Summarize paired local observations without inventing unavailable measurements."""

import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
baseline = json.loads(
    (ROOT / "data/phase7-comparison/phase6/measurements.json").read_text()
)
current = json.loads(
    (ROOT / "data/phase7-comparison/phase7/measurements.json").read_text()
)


assert baseline["hardware"] == current["hardware"], "Hardware/runtime mismatch"
assert baseline["browser"] == current["browser"], "Browser version mismatch"
assert baseline["dataset_status"] == current["dataset_status"], (
    "Dataset readiness inputs differ"
)
assert len(baseline["samples"]) == len(current["samples"]) == 10


def median(values):
    return statistics.median(values)


def p95(values):
    return statistics.quantiles(values, n=100, method="inclusive")[94]


lines = [
    "# Frontend performance benchmark",
    "",
    "## Reproduced baseline protocol",
    "",
    "The Phase 6 baseline is commit `23dadb733bff0d7cb36b70c5a68c3845a76bdc9f`. A detached worktree was retained at C:/Users/steve/.codex/worktrees/phase7-baseline/SealGuard-AI. A Windows cross-drive module-link error prevented building there, so the exact Git archive was exported to an isolated D: directory. Archive SHA-256: `99179652bdb23cdbee9e08d988306f29115dc725f2eb57028a9a2a3a62c7b1cc`.",
    "",
    "Both revisions used production webpack builds, the same installed dependencies, Node, Edge, hardware, dataset/model/report directory junctions, and scripts/benchmark-dashboard.mjs. Separate benchmark SQLite stores preserved the existing application databases. The live normal simulator used the same 2 Hz, one-asset configuration in each revision. Measurements were sequential; no build ran during a measured browser session.",
    "",
    f"Hardware: {current['hardware']['cpu']}; {current['hardware']['logical_cpus']} logical CPUs; {current['hardware']['total_ram_bytes']:,} RAM bytes; Windows {current['hardware']['release']}; Node {current['hardware']['node']}; Edge {current['browser']}. Mobile is Pixel 7 emulation, not a physical handset.",
    "",
    "The current observation is the acceptance-push-5 working tree based on 511e4e5; its source-change list is retained in raw measurements. Five sequential navigations per profile capture actual navigation load and DOMContentLoaded events, then two animation frames. Network counts/transfers cover that capture window, not indefinite background prefetch. A preliminary network-idle wait timed out; it was replaced by this common event-based protocol for both measured revisions. Cache state and other applications were uncontrolled; these small local samples do not establish causal performance improvement or field guarantees.",
    "",
]
for profile in ("desktop", "mobile"):
    before = [row for row in baseline["samples"] if row["profile"] == profile]
    after = [row for row in current["samples"] if row["profile"] == profile]
    lines += [
        f"## {profile.title()} navigation and memory",
        "",
        "Five observations per revision. p95 uses inclusive linear interpolation.",
        "",
        "| Measure | Phase 6 median | Phase 6 p95 | Phase 7 median | Phase 7 p95 | Median change |",
        "|---|---|---|---|---|---|",
    ]
    for label, extract in (
        ("Page load ms", lambda row: row["load_ms"]),
        ("DOMContentLoaded ms", lambda row: row["dcl_ms"]),
        ("JS heap MiB", lambda row: row["js_heap_bytes"] / 1048576),
        (
            "Browser working-set sum MiB",
            lambda row: row["browser_rss"]["rss_sum_bytes"] / 1048576,
        ),
        ("Requests in capture window", lambda row: row["requests"]),
        ("Transferred resource bytes", lambda row: row["transfer_bytes"]),
    ):
        b, a = [extract(row) for row in before], [extract(row) for row in after]
        delta = (median(a) / median(b) - 1) * 100 if median(b) else None
        lines.append(
            f"| {label} | {median(b):.2f} | {p95(b):.2f} | {median(a):.2f} | {p95(a):.2f} | {delta:+.1f}% |"
            if delta is not None
            else f"| {label} | {median(b):.2f} | {p95(b):.2f} | {median(a):.2f} | {p95(a):.2f} | Unavailable |"
        )
    bchart = next(row for row in baseline["charts"] if row["profile"] == profile)
    achart = next(row for row in current["charts"] if row["profile"] == profile)
    lines += ["", "| Chart/stream measurement | Phase 6 | Phase 7 |", "|---|---|---|"]
    for label, getter in (
        (
            "Sensor selection to two frames median ms (n=5)",
            lambda row: median(row["sensor_change_to_two_frames_ms"]),
        ),
        (
            "Sensor selection to two frames p95 ms (n=5)",
            lambda row: p95(row["sensor_change_to_two_frames_ms"]),
        ),
        (
            "Layout CPU delta median ms (n=5)",
            lambda row: median(
                [item["layout_ms"] for item in row["rendering_counter_deltas"]]
            ),
        ),
        (
            "Style CPU delta median ms (n=5)",
            lambda row: median(
                [item["style_ms"] for item in row["rendering_counter_deltas"]]
            ),
        ),
        (
            "Script CPU delta median ms (n=5)",
            lambda row: median(
                [item["script_ms"] for item in row["rendering_counter_deltas"]]
            ),
        ),
        ("SVG forced-layout probe ms (n=1)", lambda row: row["forced_svg_layout_ms"]),
        (
            "Accepted samples/s, actual ~10 s window",
            lambda row: row["accepted_samples_per_second"],
        ),
        (
            "Distinct rendered pressure events/s, same window",
            lambda row: row["rendered_pressure_events_per_second"],
        ),
    ):
        lines.append(f"| {label} | {getter(bchart):.3f} | {getter(achart):.3f} |")
    lines += [
        "",
        "Chart interaction timing includes server-history refresh and two animation frames. CDP layout/style/script deltas describe page work during that interaction, not isolated React component CPU. The SVG probe is a single diagnostic, not a statistically stable rendering benchmark. Rendered throughput counts unique selected-pressure events; it is distinct from all-sensor ingestion and configured publishing rate.",
        "",
    ]
lines += [
    "## Emitted browser bundle inventory",
    "",
    "| Revision | JS files | Raw bytes | Individually gzip-compressed bytes |",
    "|---|---|---|---|",
]
for data in (baseline, current):
    bundle = data["bundle"]
    lines.append(
        f"| {data['tag']} | {bundle['files']} | {bundle['raw_bytes']:,} | {bundle['gzip_bytes']:,} |"
    )
lines += [
    "",
    "These are all emitted browser chunks, not a route's first-load download. Original Phase 7 Turbopack figures are historical and must not be compared directly with this paired webpack inventory.",
    "",
    "## Memory and environment limitations",
    "",
    "Resident memory is the sum of the browser-process working sets obtained from CDP process IDs and psutil snapshots. Shared physical pages may be counted more than once; this is neither unique physical memory nor peak RSS. JS heap is a current CDP snapshot. Background applications, OS paging and cache state were uncontrolled. Initial C: disk exhaustion and the cross-drive build failure were worked around using D: build, npm and temporary directories. Cleanup of the failed C: cache was rejected by automatic approval review and was not retried by another deletion method. No user files, datasets, model artifacts or existing databases were removed.",
    "",
    "Raw observations and screenshots: ignored data/phase7-comparison/phase6 and phase7. The benchmark records actual dataset readiness responses for both revisions. Reproduce with the pinned dependencies, prepare the same read-only input junctions, use production webpack for both, then run scripts/benchmark-dashboard.mjs with isolated ports. Existing scripts/browser-resident-memory.py uses the already-declared optional psutil benchmark dependency.",
    "",
]
(ROOT / "docs/FRONTEND_PERFORMANCE_BENCHMARK.md").write_text(
    "\n".join(lines), encoding="utf-8"
)
print(
    "\n".join(
        line
        for line in lines
        if line.startswith(("| Page load", "| Browser working", "| phase"))
    )
)
