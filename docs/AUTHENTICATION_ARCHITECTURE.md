# authentication architecture

Opaque random browser sessions are backed by PostgreSQL. The server persists a SHA-256 digest of each credential and returns a host-only HttpOnly cookie. This makes revocation immediate without a separate token refresh protocol.
