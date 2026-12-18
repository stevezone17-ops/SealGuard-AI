# Observability

FastAPI records request ID, method, status and duration with structured JSON.
Authentication throttling records an event and request ID only. The new /metrics
endpoint is disabled (404) unless SEALGUARD_METRICS_TOKEN is configured with at
least32 characters. Scrapers must send Authorization: Bearer <token>; absent/wrong
tokens receive401. Use TLS or a trusted local collector outside development.

Metrics are process-local counters by five bounded status classes and total
request duration. They contain no path, workspace, asset, email or user labels.
The endpoint is not proxied through the frontend. No query-string token is accepted.
Metrics and API responses use no-store. Token configuration must remain outside Git.
Tests cover disabled/enabled protection, invalid token settings and label privacy.
