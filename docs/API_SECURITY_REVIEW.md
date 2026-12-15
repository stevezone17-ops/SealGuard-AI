# API security review

Verified opaque session revocation, generic duplicate registration responses, cross-site write rejection, membership checks, unique invitation redemption and PostgreSQL cross-workspace foreign keys. The browser proxy checks the public Origin and forwards only the session cookie. Set SEALGUARD_WEB_ORIGIN when the HTTPS reverse proxy changes the server-visible origin. PostgreSQL and Mosquitto are local-only. Production still requires least-privilege database credentials, deployed TLS, shared rate limiting and untrusted network review.
