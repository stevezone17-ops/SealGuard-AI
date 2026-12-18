# Security architecture

Phase 9 baseline: `d8b645b449106b5548e1b6b035b76dcc1c3987e0`, inspected 2026-12-18.
This is a local research system, not a certified industrial control system.

The browser uses same-origin Next.js allowlisted proxies. FastAPI authenticates
opaque PostgreSQL-backed sessions, then resolves workspace membership and role
for each protected operation. PostgreSQL stores users, session digests, evidence,
jobs and audit records. Research SQLite persistence remains a separate mode.
MQTT messages enter through bounded schema validation and a configured workspace
and asset mapping. ML and image inference load administrator-managed frozen
artifacts; arbitrary uploaded model files are not supported.

Sensitive assets include password hashes, session cookies, workspace records,
private telemetry, diagnostic evidence and local model artifacts. Never include
these in scan reports. Scans operate on source and dependency manifests; database
experiments must use separately named test databases. Docker volumes and existing
credentials remain untouched.

See [threat model](THREAT_MODEL.md), [findings](SECURITY_FINDINGS_REGISTER.md),
[audit](SECURITY_AUDIT.md) and [dependency evidence](DEPENDENCY_SECURITY_REPORT.md).
