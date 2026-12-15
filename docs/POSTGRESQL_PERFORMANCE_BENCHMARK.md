# PostgreSQL performance benchmark

A rollback-only benchmark inserted 5,000 synthetic readings in 0.8227 seconds (6,077.8 rows/s). Fifty scoped queries, each returning 100 readings, measured 2.129 ms p50 and 4.009 ms p95. PostgreSQL 17.12 ran under Docker Desktop on the Windows development machine. The insert figure excludes transaction commit, MQTT and browser processing. Execute `python -m app.services.database_benchmark` from backend.
