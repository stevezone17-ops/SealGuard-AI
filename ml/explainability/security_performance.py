"""Equivalent uncached/cached frozen-model trials, no training or optimization data access."""

import json
import platform
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
from time import perf_counter, process_time

import numpy as np
import psutil
from ml.experiments.inputs import read_partition
from ml.explainability.tree import explain
from ml.inference.registry import _deserialize, inventory, load_model


def run():
    root = Path(__file__).resolve().parents[2]
    metadata = inventory()["ai4i"]
    frame, _ = read_partition("ai4i", "Machine failure", "validation")
    frame = frame.iloc[:1]
    process = psutil.Process()
    results = {
        "platform": platform.platform(),
        "processor": platform.processor(),
        "python": platform.python_version(),
        "logical_cpus": psutil.cpu_count(),
        "artifact_sha256": metadata["artifact_sha256"],
        "n": 20,
        "scope": "single-process load/hash + predict; validation row; no HTTP/DB",
    }
    reference = load_model("ai4i", metadata, cache=False).predict_proba(frame)

    def trial(cached):
        model = load_model("ai4i", metadata, cache=cached)
        output = model.predict_proba(frame)
        np.testing.assert_allclose(output, reference, rtol=0, atol=0)
        return model

    for name, cached in (("uncached", False), ("cached", True)):
        trial(cached)
        samples, rss = [], []
        cpu = process_time()
        for _ in range(20):
            start = perf_counter()
            trial(cached)
            samples.append((perf_counter() - start) * 1000)
            rss.append(process.memory_info().rss)
        samples.sort()
        results[name] = {
            "median_ms": median(samples),
            "p95_ms": samples[18],
            "cpu_seconds": process_time() - cpu,
            "sampled_max_rss": max(rss),
        }
    before = explain(load_model("ai4i", metadata, cache=False), frame, metadata, "equivalence")
    after = explain(load_model("ai4i", metadata), frame, metadata, "equivalence")
    results["explanation_equal"] = all(
        before[key] == after[key] for key in ("records", "global", "sample_count")
    )
    if not results["explanation_equal"]:
        raise ValueError("Caching changed explanation semantics")
    results["load"] = {}
    for concurrency in (1, 2, 4, 8):
        start = perf_counter()
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            list(pool.map(lambda _: trial(True), range(24)))
        duration = perf_counter() - start
        results["load"][str(concurrency)] = {
            "requests": 24,
            "seconds": duration,
            "throughput_rps": 24 / duration,
            "errors": 0,
        }
    results["cache"] = _deserialize.cache_info()._asdict()
    results["limitations"] = (
        "Warm trials only; sampled RSS is not peak; concurrency8 capped; no industrial validation"
    )
    path = root / "data/phase9-security/model-performance.json"
    path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    run()
