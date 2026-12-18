# API security

Next.js proxies allow explicit path patterns, cap request bodies, validate cookie
syntax and reject cross-site mutation origins. FastAPI validates typed requests,
checks membership/role at protected routes and hides internal error details behind
request identifiers. SQL values remain bound parameters. Authentication profile,
password confirmation and password change schemas now reject extra keys.

These controls do not replace a deployment reverse proxy with TLS, global body
limits, shared rate limits and trusted-host configuration. Public research model
endpoints intentionally remain separate from workspace-record APIs. They require
resource limits and a deployment access policy before public exposure.
