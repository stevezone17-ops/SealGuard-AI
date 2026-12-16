"""Snapshot the working sets of exactly the supplied browser-process IDs."""

import json
import sys

try:
    import psutil
except ImportError:
    print(
        json.dumps(
            {
                "available": False,
                "reason": "Install the existing requirements-iot-benchmark.txt to enable psutil",
            }
        )
    )
    raise SystemExit(0)

measurements = []
for argument in sys.argv[1:]:
    if not argument.isdigit():
        raise SystemExit("Numeric process IDs required")
    try:
        process = psutil.Process(int(argument))
        if process.name().lower() not in {
            "msedge.exe",
            "chrome.exe",
            "chromium",
            "chrome",
            "msedge",
        }:
            continue
        measurements.append(
            {"pid": process.pid, "rss_bytes": process.memory_info().rss}
        )
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue
print(
    json.dumps(
        {
            "available": bool(measurements),
            "processes": measurements,
            "requested_pid_count": len(sys.argv) - 1,
            "measured_pid_count": len(measurements),
            "rss_sum_bytes": sum(row["rss_bytes"] for row in measurements),
            "definition": "Sum of browser-process working sets; shared physical pages may be counted more than once; not unique physical memory or peak usage.",
        }
    )
)
