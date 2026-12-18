# Production readiness gaps

Release remains blocked pending owner review and the postponed human
accessibility review. PRs 8/9 and the dependent Phase 9 PR must remain draft/unmerged.

Additional requirements before deployment:

- Per-asset MQTT identities, verified external TLS and managed credential rotation.
- Shared rate limiting, resource quotas, trusted proxies, HTTPS/HSTS and DB TLS.
- Signed model/container artifacts, immutable image digests, container scanning
  and comprehensive historical secret scanning.
- Encrypted off-host backups, retention ownership, measured recovery objectives
  and target-hardware sustained load/soak/failure drills.
- Nonce-based CSP, operational log access/retention and protected metric scraping.
- Broader hostile-input/security review and stronger branch coverage.

Local synthetic experiments do not establish industrial sensor accuracy, causal
diagnosis, certified safety, seal-defect validity or production readiness.
