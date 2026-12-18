# Deployment gates

No public deployment is authorized. Before release, require operator review of:

- HTTPS/HSTS and trusted proxy configuration, PostgreSQL transport encryption,
  least-privilege database roles and secrets storage/rotation.
- Distinct MQTT publisher/subscriber identities, per-asset ACLs and verified TLS.
- Shared multi-instance rate limits and resource quotas.
- Encrypted off-host backups, restore drills, retention and incident ownership.
- Container digest/scanner evidence, signed artifacts and resolved supply chain.
- Nonce-based CSP, load under target hardware and cold-start resource budgets.
- Deferred human keyboard/screen-reader/accessibility and dependent PR reviews.

The current research system does not certify safety, physical diagnosis or
industrial production readiness. Do not expose the local broker or database.
