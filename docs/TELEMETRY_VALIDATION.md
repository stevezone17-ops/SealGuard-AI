# Telemetry validation

Telemetry requires version 1, an approved hydraulic asset pattern, bounded run
identifier, aware UTC timestamp, nonnegative strict integer sequence, finite
numeric values, known sensor/unit pairs and consistent observed/missing quality.
Payloads above 4096 bytes are rejected; broker and application queues are bounded.
Topic/asset consistency and configured workspace mapping remain mandatory.
Unknown fields are forbidden. Missing values must not become measurement alerts.

These checks establish contract validity, not sensor authenticity. Replay
suppression is bounded and process-local; malicious publishers with valid shared
credentials remain a deployment risk. Broker ACL and real-broker regression are
recorded separately from schema-only tests.
