# Reliability validation

Isolated PostgreSQL backup/restore matched33 table fingerprints and rejected a bad
digest. Local backup1.414s/restore2.029s timings are single samples, not operational
RTO/RPO. Database-unavailable readiness, rollback, session expiry/revocation,
malformed hashes, image limits, artifact replacement and deterministic telemetry
properties have automated coverage. Real Mosquitto ACL/lifecycle tests passed.
Milestone7 Linux MQTT CI also passed including interruption/recovery.
Final local broker/security run:7 passed, no skips. Three restart-to-ready times
were640/594/625 ms; the original broker remained untouched. The earlier Docker
Desktop host-port-release failure is retained as an infrastructure limitation.

Owned HTTP benchmark servers shut down gracefully. An earlier OS process
start/stop command was rejected by automatic review; it was replaced with an
owned embedded server using graceful lifecycle, without killing existing
processes. User PostgreSQL, broker, Docker volumes and application data were not
reset. Test databases and dumps remain isolated for review.

Final browser suites passed, including a genuine MQTT-to-browser trial: 24 samples,
p50 131.80 ms, p95 262.20 ms, p99 302.40 ms on one machine. Final-head CI results
are recorded in the draft PR alongside PHASE_9_COMPLETION.
Power loss, multi-host failover, encrypted/off-site backup recovery and long-term
soak testing remain unvalidated. Frozen AI evidence remains advisory and limited
to the documented AI4I/hydraulic/metal_nut domains.
