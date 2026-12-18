# IoT security

The local Mosquitto listener is loopback-only and requires a password. A new ACL
allows only the documented telemetry, event and publisher-status namespaces.
Unrelated topics are denied. Apply configuration changes with the existing
Compose service; do not reset credentials or volumes. Tests use an independent
ephemeral broker on 18884, leaving the dashboard broker on 18883 untouched.

Actual broker/security run: 6 passed, 1 restart experiment skipped in 30.47s.
The MQTT v5 publish acknowledgement rejects an unrelated topic and accepts the
documented events namespace. Existing lifecycle and delivery tests passed on the
isolated broker. The restart test targets the default Compose project and was
intentionally not enabled against the separate security experiment.

All local research publishers still share one role. This is not per-asset identity
authorization. Before external deployment require individual publisher/service
identities, per-asset write restrictions, TLS and certificate rotation, broker
monitoring, credential rotation and operator-managed recovery procedures.
