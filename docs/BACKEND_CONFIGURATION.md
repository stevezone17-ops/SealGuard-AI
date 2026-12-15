# Backend configuration

Leave SEALGUARD_DATABASE_URL unset for the SQLite research mode. Supply a
postgresql+psycopg URL to enable PostgreSQL connectivity. Encode reserved
characters in credentials. GET /ready probes the selected database and
returns 503 on a connection failure. GET /health remains a liveness probe.
The initial repository preserves local Phase 5 telemetry files and model
artifacts. Phase 6 starts from the verified merge of PR #6 at 55191af.
