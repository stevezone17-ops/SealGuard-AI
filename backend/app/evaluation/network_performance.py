"""Bounded localhost HTTP and scoped SQL timing; writes only own synthetic fixture workspace."""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
from uuid import UUID, uuid4

import httpx
import psutil
from sqlalchemy import create_engine, select, text

from app.core.schema import explanations, recommendations
from app.services.jobs import execute

ROOT = Path(__file__).resolve().parents[3]
base = os.getenv("SEALGUARD_BENCHMARK_API_URL", "http://127.0.0.1:8220/api/v1")
results = {}
client = httpx.Client(base_url=base, timeout=30)
login = {"email": uuid4().hex + "@example.test", "password": "benchmark-only long passphrase"}
assert client.post("/auth/register", json=login).status_code == 202
assert client.post("/auth/login", json=login).status_code == 200
workspace = client.post("/workspaces", json={"name": "Isolated performance fixture"}).json()["id"]
root = "/workspaces/" + workspace
asset = client.post(
    root + "/assets", json={"name": "Benchmark fixture pump", "external_id": "hydraulic-001"}
).json()["id"]
engine = create_engine(os.environ["SEALGUARD_DATABASE_URL"], hide_parameters=True)


def measure(name, fn, n=20):
    fn()
    times = []
    for _ in range(n):
        tick = time.perf_counter()
        value = fn()
        times.append((time.perf_counter() - tick) * 1000)
    times.sort()
    results[name] = {
        "n": n,
        "warmups": 1,
        "median_ms": median(times),
        "p95_ms": times[int(0.95 * (n - 1))],
        "errors": 0,
    }
    return value


def network(path, method="GET", body=None):
    response = client.request(method, root + path, json=body)
    assert response.is_success, (path, response.status_code)
    return response.json()


prediction = network(
    "/predict/ai4i",
    "POST",
    {
        "product_type": "L",
        "air_temperature_k": 298.0,
        "process_temperature_k": 308.0,
        "rotational_speed_rpm": 1500,
        "torque_nm": 40.0,
        "tool_wear_min": 10,
    },
)
# Existing cached retrieval is separate from first computation/persistence.
tick = time.perf_counter()
network("/explanations/" + prediction["history_id"], "POST")
results["first_explanation_http"] = {
    "n": 1,
    "duration_ms": (time.perf_counter() - tick) * 1000,
    "scope": "first explanation HTTP; model may be warm from prediction; not a percentile",
}
measure(
    "cached_explanation_http", lambda: network("/explanations/" + prediction["history_id"], "POST")
)
diagnostic = network("/assets/" + asset + "/diagnostics", "POST")
measure("diagnostic_http", lambda: network("/assets/" + asset + "/diagnostics", "POST"))
measure(
    "recommendation_generation_http",
    lambda: network("/recommendations/from-diagnostic/" + diagnostic["id"], "POST"),
)


def query():
    with engine.connect() as conn:
        return conn.execute(
            select(recommendations.c.id).where(recommendations.c.workspace_id == UUID(workspace))
        ).all()


measure("scoped_query_sql", query)
with engine.connect() as conn:
    results["query_plan"] = conn.scalar(
        text(
            "EXPLAIN (ANALYZE, FORMAT JSON) SELECT id FROM recommendations "
            "WHERE workspace_id=:workspace"
        ),
        {"workspace": UUID(workspace)},
    )


def persist():
    with engine.begin() as conn:
        conn.execute(
            explanations.insert().values(
                workspace_id=UUID(workspace),
                prediction_id=UUID(prediction["history_id"]),
                method_version="bench-" + uuid4().hex[:20],
                result={"benchmark_fixture": True},
            )
        )


measure("explanation_persistence_sql_including_commit", persist)


def job():
    with engine.connect() as conn:
        return execute(conn, {"kind": "report", "workspace_id": UUID(workspace)})


measure("report_job_execute_sql", job)
for concurrency in (1, 2, 4, 8):

    def request(_):
        tick = time.perf_counter()
        response = client.get(root + "/recommendations")
        return response.status_code, (time.perf_counter() - tick) * 1000

    tick = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        out = list(pool.map(request, range(24)))
    elapsed = time.perf_counter() - tick
    times = sorted(value for _, value in out)
    results["http_concurrency_" + str(concurrency)] = {
        "n": 24,
        "median_ms": median(times),
        "p95_ms": times[22],
        "errors": sum(code != 200 for code, _ in out),
        "throughput_rps": 24 / elapsed,
    }
results["scope"] = (
    "HTTP includes localhost TCP+ASGI+middleware+DB; SQL excludes TCP/ASGI. "
    "Own synthetic workspace only; no existing job worker invoked."
)
results["resources"] = {
    "rss_bytes": psutil.Process().memory_info().rss,
    "process_cpu_seconds": sum(psutil.Process().cpu_times()[:2]),
    "note": "process snapshot, not peak; embedded trial includes client and server",
}
output = ROOT / "data" / os.getenv("SEALGUARD_BENCHMARK_DIRECTORY", "phase8-acceptance")
output.mkdir(parents=True, exist_ok=True)
(output / "network-database-benchmark.json").write_text(
    json.dumps(results, indent=2), encoding="utf-8"
)
print(json.dumps(results, indent=2))
client.close()
engine.dispose()
