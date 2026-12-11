# API design

| Method and path | Purpose |
| --- | --- |
| GET /health | Liveness of the API process |
| GET /api/v1/status | API version, environment and module availability |
| GET /docs | Interactive OpenAPI reference |
| GET /openapi.json | Machine-readable schema |

Return JSON with explicit status codes. Use a stable error envelope with code, message and correlation ID. Keep environment names non-sensitive. Do not report dependent-system readiness unless it is independently checked. Additive contract change is preferred within v1. Breaking changes require a new version.
