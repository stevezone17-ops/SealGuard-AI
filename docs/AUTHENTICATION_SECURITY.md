# Authentication security

Passwords use scrypt (N=32768, r=8, p=1), random 16-byte salts and constant-time
digest comparison. Malformed persisted hashes now fail closed after a normal
derivation rather than raising an exception. Authentication mutation schemas
explicitly reject unknown fields, including attempted role/active assignment.
Registration remains enumeration-neutral (202); failed login remains 401.

The current process-local 10 attempts/60s limiter is bounded to 2048 keys and
does not trust arbitrary forwarded headers. Multi-instance deployment needs a
shared, proxy-aware limiter and an explicitly trusted proxy configuration.
No new authentication mechanism or password reset was introduced.
