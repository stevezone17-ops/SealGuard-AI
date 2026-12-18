# Session security

Session cookies contain random 32-byte opaque tokens. PostgreSQL stores only
SHA-256 token digests. Cookies are HttpOnly, SameSite=Strict, path=/ and Secure
in production; expiry is eight hours. Every authenticated lookup checks expiry
and active account state. Logout revokes the presented session; password change
and deactivation revoke all account sessions. No JWT or localStorage credential
storage is used.

Regression coverage checks expired session rejection, fresh token issuance,
logout replay rejection and malformed stored password rejection. Independent
device sessions remain valid until logout, expiry or account-wide revocation.
Transport TLS and a correctly configured production environment remain operator
requirements; localhost development cookies intentionally support HTTP.
