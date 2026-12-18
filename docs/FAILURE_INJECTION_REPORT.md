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

API timeout, broker interruption, worker interruption and browser partial-network
cases require final regression evidence. A closed-port database probe is not a
real database restart experiment. No user containers were interrupted.
