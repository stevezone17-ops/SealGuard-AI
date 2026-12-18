"""Run a real loopback HTTP trial with graceful server lifecycle and isolated DB only."""

import json
import os
import runpy
import threading
import time
from pathlib import Path

import httpx
import psutil
import uvicorn
from sqlalchemy.engine import make_url

from app.core.config import Settings
from app.main import create_app


def main():
    url = os.environ["SEALGUARD_TEST_DATABASE_URL"]
    if not (make_url(url).database or "").startswith("sealguard_phase9_"):
        raise ValueError("Only a Phase 9 isolated database is permitted")
    server = uvicorn.Server(
        uvicorn.Config(
            create_app(Settings(environment="test", database_url=url, embedded_job_worker=False)),
            host="127.0.0.1",
            port=8220,
            log_level="warning",
        )
    )
    thread = threading.Thread(target=server.run, daemon=True)
    process = psutil.Process()
    samples = []
    sampling = threading.Event()

    def sample():
        while not sampling.wait(0.02):
            samples.append(process.memory_info().rss)

    sampler = threading.Thread(target=sample, daemon=True)
    cpu_start = sum(process.cpu_times()[:2])
    start = time.perf_counter()
    sampler.start()
    previous = os.environ.get("SEALGUARD_DATABASE_URL")
    os.environ["SEALGUARD_DATABASE_URL"] = url
    os.environ["SEALGUARD_BENCHMARK_DIRECTORY"] = "phase9-security"
    thread.start()
    try:
        for _ in range(60):
            if not thread.is_alive():
                raise RuntimeError("Trial server did not start")
            if server.started:
                break
            time.sleep(0.1)
        else:
            raise TimeoutError("Trial startup deadline")
        with httpx.Client() as client:
            if client.get("http://127.0.0.1:8220/ready").status_code != 200:
                raise RuntimeError("Isolated database not ready")
        runpy.run_module("app.evaluation.network_performance", run_name="__main__")
    finally:
        server.should_exit = True
        thread.join(timeout=15)
        sampling.set()
        sampler.join(timeout=2)
        Path("../data/phase9-security/network-resources.json").write_text(
            json.dumps(
                {
                    "sampled_peak_rss_bytes": max(samples, default=0),
                    "samples": len(samples),
                    "interval_ms": 20,
                    "wall_seconds": time.perf_counter() - start,
                    "cpu_seconds": sum(process.cpu_times()[:2]) - cpu_start,
                    "scope": "client plus embedded real HTTP server; sampled peak, not host peak",
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        if previous is None:
            os.environ.pop("SEALGUARD_DATABASE_URL", None)
        else:
            os.environ["SEALGUARD_DATABASE_URL"] = previous
        if thread.is_alive():
            raise TimeoutError("Trial server graceful shutdown deadline")


if __name__ == "__main__":
    main()
