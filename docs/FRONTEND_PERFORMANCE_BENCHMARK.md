# Frontend performance benchmark

## Reproduced baseline protocol

The Phase 6 baseline is commit `23dadb733bff0d7cb36b70c5a68c3845a76bdc9f`. A detached worktree was retained at C:/Users/steve/.codex/worktrees/phase7-baseline/SealGuard-AI. A Windows cross-drive module-link error prevented building there, so the exact Git archive was exported to an isolated D: directory. Archive SHA-256: `99179652bdb23cdbee9e08d988306f29115dc725f2eb57028a9a2a3a62c7b1cc`.

Both revisions used production webpack builds, the same installed dependencies, Node, Edge, hardware, dataset/model/report directory junctions, and scripts/benchmark-dashboard.mjs. Separate benchmark SQLite stores preserved the existing application databases. The live normal simulator used the same 2 Hz, one-asset configuration in each revision. Measurements were sequential; no build ran during a measured browser session.

Hardware: 12th Gen Intel(R) Core(TM) i5-12450HX; 12 logical CPUs; 16,873,545,728 RAM bytes; Windows 10.0.26300; Node v22.23.2; Edge 159.0.4402.55. Mobile is Pixel 7 emulation, not a physical handset.

The current observation is the acceptance-push-5 working tree based on 511e4e5; its source-change list is retained in raw measurements. Five sequential navigations per profile capture actual navigation load and DOMContentLoaded events, then two animation frames. Network counts/transfers cover that capture window, not indefinite background prefetch. A preliminary network-idle wait timed out; it was replaced by this common event-based protocol for both measured revisions. Cache state and other applications were uncontrolled; these small local samples do not establish causal performance improvement or field guarantees.

## Desktop navigation and memory

Five observations per revision. p95 uses inclusive linear interpolation.

| Measure | Phase 6 median | Phase 6 p95 | Phase 7 median | Phase 7 p95 | Median change |
|---|---|---|---|---|---|
| Page load ms | 247.80 | 461.26 | 399.60 | 486.16 | +61.3% |
| DOMContentLoaded ms | 247.50 | 448.54 | 396.60 | 484.84 | +60.2% |
| JS heap MiB | 8.75 | 11.65 | 8.63 | 12.02 | -1.4% |
| Browser working-set sum MiB | 508.92 | 522.57 | 516.88 | 528.43 | +1.6% |
| Requests in capture window | 25.00 | 25.00 | 23.00 | 27.00 | -8.0% |
| Transferred resource bytes | 17051.00 | 152043.20 | 7444.00 | 150431.40 | -56.3% |

| Chart/stream measurement | Phase 6 | Phase 7 |
|---|---|---|
| Sensor selection to two frames median ms (n=5) | 409.400 | 476.197 |
| Sensor selection to two frames p95 ms (n=5) | 842.134 | 988.425 |
| Layout CPU delta median ms (n=5) | 2.956 | 8.119 |
| Style CPU delta median ms (n=5) | 0.563 | 3.110 |
| Script CPU delta median ms (n=5) | 15.063 | 22.866 |
| SVG forced-layout probe ms (n=1) | 0.300 | 0.200 |
| Accepted samples/s, actual ~10 s window | 17.986 | 17.999 |
| Distinct rendered pressure events/s, same window | 0.999 | 1.000 |

Chart interaction timing includes server-history refresh and two animation frames. CDP layout/style/script deltas describe page work during that interaction, not isolated React component CPU. The SVG probe is a single diagnostic, not a statistically stable rendering benchmark. Rendered throughput counts unique selected-pressure events; it is distinct from all-sensor ingestion and configured publishing rate.

## Mobile navigation and memory

Five observations per revision. p95 uses inclusive linear interpolation.

| Measure | Phase 6 median | Phase 6 p95 | Phase 7 median | Phase 7 p95 | Median change |
|---|---|---|---|---|---|
| Page load ms | 137.10 | 333.50 | 146.60 | 341.18 | +6.9% |
| DOMContentLoaded ms | 132.90 | 230.30 | 145.40 | 261.62 | +9.4% |
| JS heap MiB | 8.26 | 11.75 | 8.95 | 12.01 | +8.3% |
| Browser working-set sum MiB | 525.00 | 534.67 | 543.75 | 553.09 | +3.6% |
| Requests in capture window | 19.00 | 24.60 | 21.00 | 27.80 | +10.5% |
| Transferred resource bytes | 2594.00 | 139378.40 | 14211.00 | 130806.20 | +447.8% |

| Chart/stream measurement | Phase 6 | Phase 7 |
|---|---|---|
| Sensor selection to two frames median ms (n=5) | 392.812 | 408.855 |
| Sensor selection to two frames p95 ms (n=5) | 407.277 | 817.954 |
| Layout CPU delta median ms (n=5) | 3.004 | 8.403 |
| Style CPU delta median ms (n=5) | 0.473 | 2.448 |
| Script CPU delta median ms (n=5) | 16.263 | 21.475 |
| SVG forced-layout probe ms (n=1) | 0.200 | 0.400 |
| Accepted samples/s, actual ~10 s window | 17.972 | 17.997 |
| Distinct rendered pressure events/s, same window | 0.998 | 1.000 |

Chart interaction timing includes server-history refresh and two animation frames. CDP layout/style/script deltas describe page work during that interaction, not isolated React component CPU. The SVG probe is a single diagnostic, not a statistically stable rendering benchmark. Rendered throughput counts unique selected-pressure events; it is distinct from all-sensor ingestion and configured publishing rate.

## Emitted browser bundle inventory

| Revision | JS files | Raw bytes | Individually gzip-compressed bytes |
|---|---|---|---|
| phase6 | 29 | 963,446 | 300,005 |
| phase7 | 33 | 1,023,914 | 320,381 |

These are all emitted browser chunks, not a route's first-load download. Original Phase 7 Turbopack figures are historical and must not be compared directly with this paired webpack inventory.

## Memory and environment limitations

Resident memory is the sum of the browser-process working sets obtained from CDP process IDs and psutil snapshots. Shared physical pages may be counted more than once; this is neither unique physical memory nor peak RSS. JS heap is a current CDP snapshot. Background applications, OS paging and cache state were uncontrolled. Initial C: disk exhaustion and the cross-drive build failure were worked around using D: build, npm and temporary directories. Cleanup of the failed C: cache was rejected by automatic approval review and was not retried by another deletion method. No user files, datasets, model artifacts or existing databases were removed.

Raw observations and screenshots: ignored data/phase7-comparison/phase6 and phase7. The benchmark records actual dataset readiness responses for both revisions. Reproduce with the pinned dependencies, prepare the same read-only input junctions, use production webpack for both, then run scripts/benchmark-dashboard.mjs with isolated ports. Existing scripts/browser-resident-memory.py uses the already-declared optional psutil benchmark dependency.
