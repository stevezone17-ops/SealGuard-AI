# Phase 8 final acceptance performance

Measurements below are new bounded local trials, not substituted from prior phases. Windows11build26300, Python3.12.3, Node22.23.2, Intel i5-12450HX/12logical CPUs, RAM16,873,545,728bytes. Background test load/cache effects were not controlled; no production-capacity claim. Frozen artifact digests and exact measurement scopes are in raw ignored JSON.

|Computation-only|N|Median ms|p95 ms|
|---|---:|---:|---:|
|ai4i_inference|20|23.6956|28.0645|
|ai4i_treeshap|20|38.1695|41.7952|
|patchcore_scoring|20|110.0962|118.2214|
|visual_explanation_mapping|20|82.2448|85.7305|

One warmup,20calls; no model loading/training/DB/network in timed calls. Vision scoring uses one genuine metal_nut train/good image for timing only; overlay mapping measured separately on actual map. AI4I digest ec5c03cda0000c89fe1ebda8681135cb92d5d5e47a83e28249a9124d42107914; vision digest c7dad7b08b4cc70e2326905e9d934dfed3dc1104de144be0c492ae8db5fdeacb. Sampled end RSS 582258688bytes, not peak. Hydraulic per-class8-row durations are in EXPLANATION_EVALUATION.md.

|Database/network operation|N|Median ms|p95 ms|
|---|---:|---:|---:|
|cached_explanation_http|20|48.3106|54.3269|
|diagnostic_http|20|58.0064|70.9510|
|recommendation_generation_http|20|62.1005|90.1281|
|scoped_query_sql|20|8.3148|9.4818|
|explanation_persistence_sql_including_commit|20|10.2356|12.4856|
|report_job_execute_sql|20|15.8421|18.0756|
|http_concurrency_1|24|42.8567|51.4937|
|http_concurrency_2|24|45.2390|65.1118|
|http_concurrency_4|24|69.5559|143.8787|

HTTP includes localhost TCP, middleware, pooling, authorization and SQL. SQL query/persistence/report-job execution excludes TCP/ASGI; persistence includes commit. Recommendation timings include idempotent processing of one diagnostic source. First explanation request was 144.096ms (n1; not a percentile). Report job benchmark times the existing scoped execute function, not queue wait or an unrelated worker. No queued user jobs were consumed. Warmup1 followed by20samples; p99 not claimed for20/24samples.

|HTTP concurrency|N|Throughput/s|Errors|
|---|---:|---:|---:|
|1|24|22.909|0|
|2|24|40.259|0|
|4|24|49.958|0|

Dedicated synthetic workspace only; concurrency1/2/4,24requests each, connection pool within supported bounds, recovery GET200. Separate ASGI/TestClient role/load trial: 1.828125process CPU seconds and sampled RSS 468926464bytes. Network client snapshot: 3.125CPU seconds/79314944RSS bytes. These are measured process scopes, not continuous server peak or system CPU utilization. No exhaustion-based stress testing.

Reproduction: python -m ml.explainability.performance from repository root; python -m app.evaluation.network_performance from backend with the authorized DB URL and a loopback backend on8220 (embedded worker disabled). test_acceptance_security.py records bounded ASGI concurrency. Raw: data/phase8-acceptance/{computation-benchmark,network-database-benchmark,security-load}.json. Browser timing is recorded separately after real artifact warmup and includes automation/HTTP/DOM/two animation frames; not isolated rendering CPU. Actual cold imports under simultaneous test memory pressure exceeded the existing15second frontend proxy deadline; the API completed while the frontend reported failure. This is retained as a limitation; serial warmed browser verification is separate, and no timeout/security gate was disabled.

## Warmed browser action timings

desktop: global request-to-two-frames 853.494ms (n1); dependence-chart automation-to-two-frames median 299.262ms (n5). Includes automation and rendering; global action includes HTTP. No p95/p99 claim for these small samples. Artifact warmup uses a separate synthetic workspace; model weights remain frozen.

mobile: global request-to-two-frames 887.340ms (n1); dependence-chart automation-to-two-frames median 293.093ms (n5). Includes automation and rendering; global action includes HTTP. No p95/p99 claim for these small samples. Artifact warmup uses a separate synthetic workspace; model weights remain frozen.


Optional benchmark resource dependency: install ml/requirements-benchmark.txt into the existing project venv (psutil7.0.0; already present during measurements). It is not needed for the application runtime.

## Final role/load rerun provenance

The final role-matrix rerun writes the latest security-load.json. Its measured process CPU time is 1.671875seconds and sampled RSS 469581824bytes. Earlier numbers above belong to the earlier trial; do not interpret run-to-run differences as improvements. Both are local ASGI/TestClient scopes.

Software versions: {"SQLAlchemy": "2.0.48", "fastapi": "0.167.0", "node": "v22.23.2", "numpy": "2.2.6", "pandas": "2.2.3", "psutil": "7.0.0", "psycopg": "3.3.3", "python": "3.12.3", "scikit-learn": "1.7.0", "torch": "2.8.0", "torchvision": "0.23.0", "xgboost": "3.0.2"}.
