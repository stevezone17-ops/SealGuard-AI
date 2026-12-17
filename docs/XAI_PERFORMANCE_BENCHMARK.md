# Measured Phase 8 performance

{
  "diagnostic_120_rows": {
    "n": 100,
    "median_ms": 1.4707499999531137,
    "p95_ms": 3.1872999998086016,
    "p99_ms": 3.6324000002423418
  },
  "priority_existing_alert": {
    "n": 100,
    "median_ms": 0.0013999997463542968,
    "p95_ms": 0.0016999997569655534,
    "p99_ms": 0.005599999894911889
  },
  "resource_scope": {
    "process_cpu_seconds": 0.1875,
    "wall_seconds": 0.18041819999962172,
    "max_sampled_rss_bytes": 20230144,
    "note": "Sampled RSS, not continuous peak; CPU time for this bounded Python process only"
  },
  "environment": {
    "platform": "Windows-11-10.0.26300-SP0",
    "python": "3.12.3",
    "cpu": "Intel64 Family 6 Model 151 Stepping 2, GenuineIntel",
    "logical_cpus": 12,
    "ram_bytes": 16873545728
  }
}

Diagnostic: 120 rows, 300-second window, 100 runs after five warmups. Priority: existing recorded incident, 100 runs. No network/database time included. RSS is sampled process working set, not continuous peak. CPU seconds are process time; no machine-wide utilization inference. SHAP: median 9.5033ms, p95 10.0550ms for ten warmed single-row calls; max additivity error 2.38419e-6, exact repeatability for fixed inputs. See EXPLANATION_EVALUATION.md. Inference/CV benchmarks remain frozen Phase 3/4 values, not remeasured Phase 8. Database/API/background-job/new frontend timing are unavailable for this phase; existing Phase 7 results are not substituted.
