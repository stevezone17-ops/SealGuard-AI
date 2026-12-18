# Failure injection evidence

| Fault | Isolation / expected behavior | Evidence |
| --- | --- | --- |
| PostgreSQL unavailable | Closed loopback port; readiness 503, no credential disclosure | test_properties.py |
| Transaction interruption | Synthetic workspace insert rolled back after injected exception | test_properties.py |
| Duplicate/future/wrong-topic telemetry | Deterministic generated examples; rejected without duplicate state | test_properties.py |
| Corrupt image / oversized image | Temporary inputs; controlled 415/413 | test_vision.py |
| Artifact replacement | Hash mismatch rejected; only verified bytes deserialized | test_security_boundaries.py |
| Unauthorized broker topic | Dedicated real Mosquitto; negative MQTT v5 PUBACK | Broker security run: 6 passed, 1 default-project restart case skipped |
| Corrupt backup digest | Separate restored database; failure before restore | Recovery experiment: verified |

Combined backend/ML regression including new property and database failure tests:
114 passed, 6 broker-dependent skips, 235.52 seconds. Forty generated examples
exercise each telemetry invariant within the single property test invocation.

Final broker/security run:7 passed with no skips in19.59 seconds. Three isolated
broker interruption cycles recovered in640/594/625 ms, with offline durations
1015/1015/1031 ms. A prior Docker Desktop port-release error is preserved in the
failed trial log; only that explicit infrastructure error permits up to3 bounded
start attempts. The successful trial used one attempt per cycle.

Worker lease-recovery tests are included in the full regression. Browser503
partial-service recovery passed desktop/mobile. A closed-port database probe is
not a real database restart experiment; host power loss and long-term resource
pressure remain untested. No user containers were interrupted.
