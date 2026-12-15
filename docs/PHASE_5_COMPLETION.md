# Phase 5 engineering report

## Scope and verification

The Phase 5 branch starts at a13dd53, the verified merge of Phase 4
benchmark PR #5. PR #4 was also verified merged. Phase 4 results remain
documented separately. This phase ran on Windows with an Intel i5-12450HX,
Python 3.12.3, Node 22.23.2 and Docker Engine 29.7.2.
Docker Desktop's virtual disks are under D:/Docker Data/DockerDesktopWSL.

The research simulator emits reproducible synthetic measurements. The
same telemetry contract supports explicitly labeled historical UCI replay.
FastAPI exposes live SSE, ingestion counters, history, twin snapshots and
research alerts. SQLite retains local measurements and deduplicates redelivery.
The monitoring path abstains from existing benchmark model inference on
synthetic input. There is no physical machinery control.

Phase 4 recorded 335 licensed metal_nut images and 115 official test
images. PatchCore recorded image AUROC 0.9472, AP 0.9884 and F1 0.8519.
Pixel AUROC was 0.9073, pixel AP 0.5749 and mask IoU 0.0226, with 24 missed
anomalies and median CPU scoring time 219.4 ms. [Phase 4 benchmark](VISUAL_MODEL_COMPARISON.md)

Local Mosquitto tests verified an authenticated round trip, anonymous
connection rejection, and duplicate delivery through the actual backend
and SQLite persistence. Secrets and generated databases are ignored by Git.

## Experiments

Twelve bounded in-process cases across one and four assets measured
30.0 to 100.2 events/s and per-case p95 processing latency of 11.78 to
65.43 ms. Final database sizes ranged from 61,440 to 868,352 bytes.
First combined-fault alerts occurred 13–14 simulated seconds after onset.
Combined incidents alerted on 10 of 10 assets. None of 10 normal
comparisons alerted. All 10 communication-loss events lacked measurement
alerts. See [performance details](IOT_PERFORMANCE_BENCHMARK.md) and
[fault results](FAULT_SCENARIO_RESULTS.md). Broker-to-browser performance,
reconnection timing and peak memory were unmeasured. These are research
simulation findings.

Telemetry silence changes the twin freshness state but has no dedicated
alert. MQTT support uses the telemetry topic. Broker Last Will and
separate status and event topics remain unimplemented.

## Milestones

| Push | Scope | Commit |
| ---: | --- | --- |
| 1 | Telemetry contract and architecture | bdb6580 |
| 2 | Seeded simulator | ef6d823 |
| 3 | Authenticated MQTT | 68957fe |
| 4 | Ingestion and SSE | f8e6eda |
| 5 | SQLite and statistics | a5c8b31 |
| 6 | Twin state and lifecycle | ecba6b0 |
| 7 | Alerts and model compatibility | d356202 |
| 8 | Monitoring dashboard | 99458a8 |
| 9 | Replay and measured experiments | 5efd979 |
| 10 | Regression, security, CI and tooling | Enclosing commit |

## Reproduction and readiness

[Architecture](IOT_ARCHITECTURE.md), [sensor specifications](SENSOR_SPECIFICATIONS.md),
[health methodology](ASSET_HEALTH_METHODOLOGY.md) and [startup commands](IOT_DEVELOPMENT_GUIDE.md)
describe the interfaces and reproduction steps. The broker uses loopback and
requires credentials. Remote operation requires authenticated access and TLS.
Simulation results do not establish physical asset or rubber seal performance.

Phase 6 remains subject to explicit approval. The current results support
continued research engineering and leave operational readiness unverified.

The final local checks passed 43 ML tests, 22 backend tests with the broker
suite disabled, three broker integration tests with Mosquitto, nine frontend
unit tests and ten Edge browser tests. Ruff lint and formatting, ESLint,
TypeScript, the production build and Axe checks passed. An initial browser
run timed out using the sensor label locator. The accessible combobox
locator passed subsequently on desktop and mobile.
