# Performance comparison

| Equivalent workload | Before | After | Interpretation |
| --- | --- | --- | --- |
| AI4I verified load + prediction median | 20.269 ms | 13.468 ms |33.55% lower in20warm samples; same process/input/artifact |
| Same workload p95 | 20.705 ms | 14.489 ms | Sample statistic, not a service SLO |
| Prediction values | Uncached reference | Exact match | rtol0/atol0 |
| Explanation values | Uncached reference | Exact match | Records/global values compared, excluding timestamps/duration |
| Visual runtime upgrade | Torch 2.8.0 | Torch 2.13.0 | One frozen train/good sample score/field exactly equal |

HTTP/SQL and vision warm timings are in the separate performance reports. They
are actual observations, not equivalent before/after comparisons with Phase 8.
Three process-cold trials are distinct from20sample warm trials. HTTP concurrency
8underperformed4; model threading also reduced throughput. No universal speedup,
distributed scalability or industrial real-time guarantee is claimed.
