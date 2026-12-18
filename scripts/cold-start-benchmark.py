"""Three fresh-process scientific import/load trials; no HTTP latency substitution."""

import json
import subprocess
import sys
from pathlib import Path
from time import perf_counter

root = Path(__file__).resolve().parents[1]
program = """
import json
from time import perf_counter
start = perf_counter()
from ml.inference.registry import inventory, load_model
from ml.experiments.inputs import read_partition
metadata = inventory()['ai4i']
model = load_model('ai4i', metadata)
frame, _ = read_partition('ai4i', 'Machine failure', 'validation')
model.predict_proba(frame.iloc[:1])
print(json.dumps({'import_load_predict_ms': (perf_counter()-start)*1000}))
"""
samples = []
for _ in range(3):
    start = perf_counter()
    completed = subprocess.run(
        [sys.executable, "-c", program],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=90,
        check=True,
    )
    sample = json.loads(completed.stdout)
    sample["process_wall_ms"] = (perf_counter() - start) * 1000
    samples.append(sample)
report = {
    "samples": samples,
    "n": 3,
    "scope": "fresh Python process, scientific imports + verified AI4I load + predict; no HTTP/browser",
    "limitations": "filesystem cache uncontrolled; no percentile estimate from three samples",
}
(root / "data/phase9-security/cold-start.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(json.dumps(report, indent=2))
