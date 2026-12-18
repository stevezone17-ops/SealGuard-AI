# Bounded local load

Actual HTTP recommendation reads: 24 requests at each concurrency; zero errors.

| Concurrency | Requests/s | p95 ms |
| --- | --- | --- |
| 1 | 50.030 | 25.124 |
| 2 | 84.359 | 27.608 |
| 4 | 105.897 | 52.480 |
| 8 | 94.182 | 114.856 |

Higher concurrency did not monotonically improve throughput. Concurrency 16 was
not attempted on this local machine. No scalable industrial deployment claim.
Process resource sampling every20ms: 334 samples, sampled peak RSS347,803,648bytes,
CPU6.34375seconds over10.62871seconds. This includes embedded HTTP server and
client; it is not host peak or a server-only resource profile.

Cached model computation separately achieved72.92/60.20/55.45/56.34requests/s at
concurrency1/2/4/8; no throughput improvement claim under threads. Network,
computation and broker-to-browser latency are distinct measurements.
