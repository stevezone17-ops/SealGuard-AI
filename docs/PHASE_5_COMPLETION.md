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

## Original experiments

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

These gaps described the original ten pushes. The reliability follow-up is recorded below.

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
| 10 | Regression, security, CI and tooling | bb95cc7 |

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

## Reliability completion

| Push | Scope | Verified commit |
| ---: | --- | --- |
| 1 | Communication-loss alerts and recovery | 813b542 |
| 2 | MQTT retained lifecycle status, event topics and Last Will | 7405814 |
| 3 | Reconnection, restored subscriptions and redelivery checks | 925c941 |
| 4 | MQTT-to-browser latency tracing | d921309 |
| 5 | Resource and alert evaluation | f9ba658 |
| 6 | Final regression and engineering record | Enclosing commit |

The watchdog opens once per asset after eight seconds of silence by
default. Two advancing fresh observations resolve the alert by default.
Delayed telemetry does not establish that a connection has recovered,
and a communication warning does not establish equipment damage.
Missing readings interrupt the measurement alert streak.

Mosquitto verified retained online and stopped transitions, unexpected
disconnect Last Will, authenticated event delivery, and resubscription
after three broker interruptions. The first restart-to-ready trial set
measured 1094, 625 and 671 ms. [MQTT setup and method](MQTT_CONFIGURATION.md)

On a single Windows host, 24 displayed pressure updates had publication-to-
browser p50 180.2 ms, p95 451.9 ms, and p99 454.3 ms. Throughput was 0.987
displayed pressure samples/s with one-second coalesced SSE snapshots.
P95 publication-to-ingestion was 7.436 ms and p95 ingestion-to-SSE
was 411.521 ms. [Tracing procedure](IOT_PERFORMANCE_BENCHMARK.md)

The one-minute paced trial accepted 2160 measurements at 36.0 samples/s.
The process sampled a peak RSS of 44,351,488 bytes and consumed 19.359 CPU
seconds. The SQLite main file grew by 1,236,992 bytes. Fixed simulated
rules detected all 10 combined and all 10 communication-loss incidents,
with zero false alerts in 10 normal cases. Delays were 13–14 simulated
seconds for combined faults and 7 after communication-loss onset.
[Resource and alert results](IOT_RESOURCE_EVALUATION.md)

### Remaining limitations

The browser run samples one display configuration. Restart checks cover
a local broker and three interruptions. Resource values describe the
bounded single-host workloads and process RSS, excluding the broker and
browser. The alert results describe synthetic incidents. The system does
not establish rubber-seal performance or readiness for physical operation.
Phase 6 research engineering is ready for consideration after approval.

Final local regression passed 43 ML tests, 24 backend tests, nine frontend
unit tests and ten desktop/mobile browser tests. Five opted-in real
Mosquitto tests and the separate 24-sample desktop latency trial passed.
Ruff lint and formatting, ESLint, TypeScript, Axe and the production
build passed. The MQTT CI job runs the broker interruption test.
See PR #6 for the final branch and pull request workflow results.
