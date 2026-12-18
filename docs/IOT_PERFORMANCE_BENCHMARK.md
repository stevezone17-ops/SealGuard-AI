# IoT performance benchmark

Bounded Windows in-process runs used a new SQLite database per case and
one transaction per measurement. Throughput includes telemetry generation,
validation and persistence. Processing p95 includes serialization,
validation and persistence per event. CPU seconds are process time.
Database size is the final SQLite main file. These runs do not establish
sustained service capacity or broker-to-browser latency.

## MQTT to browser method

Execute the opt-in latency test against the same local Docker broker used
by the backend. Set SEALGUARD_MQTT_ENABLED=true and
SEALGUARD_TEST_MQTT_BROWSER=1, supply broker credentials and run
`npm run test:e2e -- iot-latency.spec.ts --project desktop` from frontend
after a production build. For Windows set SEALGUARD_TEST_PYTHON to the
backend virtual-environment interpreter and PLAYWRIGHT_CHANNEL=msedge.

The simulator stamps event time immediately before publishing through
Paho. The broker delivers to FastAPI, which records acceptance and SSE
emission times. The browser records its time after two animation frames
following the React effect for the displayed reading. Both processes use
the same Windows host clock. The result is a browser-render estimate.
The Docker guest clock is not sampled. Results use one pressure
reading per distinct sequence delivered by the one-second SSE snapshots.
This intentionally measures coalesced display updates.

| Scenario | Seed | Assets | Accepted | Events/s | P95 ms | CPU s | DB bytes | Alerted assets | Earliest alert delay s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| normal | 127 | 1 | 360 | 30 | 65.432 | 2.859 | 249856 | 0 | — |
| normal | 127 | 4 | 1440 | 61 | 37.995 | 9.438 | 868352 | 0 | — |
| normal | 241 | 1 | 360 | 81.8 | 12.974 | 2.391 | 249856 | 0 | — |
| normal | 241 | 4 | 1440 | 94.4 | 12.653 | 8.922 | 868352 | 0 | — |
| combined | 127 | 1 | 360 | 70.9 | 13.22 | 1.75 | 249856 | 1 | 14 |
| combined | 127 | 4 | 1440 | 99.3 | 13.281 | 8.125 | 868352 | 4 | 13 |
| combined | 241 | 1 | 360 | 100.2 | 11.78 | 2.109 | 249856 | 1 | 14 |
| combined | 241 | 4 | 1440 | 37.9 | 47.408 | 9.922 | 868352 | 4 | 13 |
| communication_loss | 127 | 1 | 45 | 90.5 | 14.168 | 0.328 | 61440 | 0 | — |
| communication_loss | 127 | 4 | 180 | 84.5 | 14.794 | 1.047 | 143360 | 0 | — |
| communication_loss | 241 | 1 | 45 | 77.4 | 20.962 | 0.266 | 61440 | 0 | — |
| communication_loss | 241 | 4 | 180 | 65.7 | 43.447 | 0.859 | 143360 | 0 | — |

The final Windows run used Edge, 2 Hz sampling, nine sensors, one asset,
QoS 1 and a fresh broker session. Across 24 distinct rendered pressure
updates, publication-to-render p50 was 180.2 ms, p95 was 451.9 ms and
p99 was 454.3 ms (nearest rank). Render throughput was 0.987 pressure
updates/s. The backend accepted 432 telemetry messages at the measurement
checkpoint and recorded zero transport drops. An initial run recorded nine
startup drops. The publisher now waits up to three seconds for readiness
before simulation output begins.

## Phase 9 regression (2026-12-18)

Actual Mosquitto → FastAPI → streaming → Chrome rendering, single-machine clocks,
dedicated loopback broker, production Next server: 24 unique sequence samples;
p50 131.80ms, p95 262.20ms, p99 302.40ms (nearest rank). Observed rendering rate
was 0.974 unique sequences/s; backend accepted 441 individual sensor messages.
This is not maximum broker or ingestion throughput. Desktop passed; mobile is
intentionally excluded from the synchronized timing experiment. Raw traces are
under ignored data/phase9-security/browser-mqtt. These timings are not inferred
from in-process processing latency and do not establish an industrial real-time SLO.
