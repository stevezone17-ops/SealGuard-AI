# Backend performance

2026-12-18, Windows 11, Python 3.12.3, 12 logical CPUs, localhost PostgreSQL.
Actual TCP HTTP via an owned embedded Uvicorn server; isolated synthetic workspace.
Twenty sequential samples after one warmup per operation:

| Operation | Median ms | p95 ms |
| --- | --- | --- |
| Stored explanation HTTP | 24.484 | 30.823 |
| Diagnostic HTTP | 30.239 | 33.748 |
| Recommendation generation HTTP | 27.898 | 30.756 |
| Scoped SQL read | 3.911 | 4.902 |
| Explanation SQL insert + commit | 5.212 | 6.401 |
| Scoped report execution SQL | 7.417 | 8.924 |

All sampled requests succeeded. HTTP includes TCP/ASGI/middleware/DB; SQL does
not. First explanation is not a process-cold measure because prediction already
loaded its model. No backend-wide speedup is inferred from older Phase 8 timings.
Raw evidence: data/phase9-security/network-database-benchmark.json.
