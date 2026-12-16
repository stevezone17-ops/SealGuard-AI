# Frontend data performance

Research telemetry histories request at most 200 points, refresh every two seconds and abort stale reads on selection/unmount. Live snapshot state is capped at 1,000 records and event deduplication at 4,000 identities. Comparisons use separate bounded queries and labeled units. Actual ingestion, distinct stream observations and selected-chart render rates are different measurements.

The dedicated fleet performs searching, filtering, sorting, paging and totals in PostgreSQL. Overview aggregates cover all workspace records; the legacy console’s local filter remains page bounded. Related histories and CSV exports remain explicitly bounded. Actual reproduced Phase 6/current page, chart, network, heap, resident working-set and bundle measurements are in FRONTEND_PERFORMANCE_BENCHMARK.md. Do not equate configuration limits with measured throughput.
