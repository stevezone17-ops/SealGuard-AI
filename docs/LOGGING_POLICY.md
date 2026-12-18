# Logging policy

Log operational events with request IDs, status, duration and exception type.
Never log passwords, session/cookie headers, database URLs, bearer credentials,
raw telemetry/image bodies, email addresses or model input records. Do not put
high-cardinality identity values into metrics. SQLAlchemy hides parameter values.
Authentication throttling intentionally omits client IP and account identifiers.

Access to logs is operator-controlled. This phase does not introduce external
log shipping or new private-data collection. Retention/redaction and incident
response ownership must be configured before deployment. Logs are diagnostic
evidence, not a tamper-proof audit archive.
