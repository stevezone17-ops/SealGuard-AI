# Phase 9 initial security audit

This is a source/configuration review and local automated assessment, not a
penetration test or certification. Scope and abuse cases are in the threat model.

Reviewed authentication/session implementation, workspace authorization, MQTT
configuration, image decode limits, frozen model loading, background jobs,
database backup scripts, frontend allowlisted proxies and workflow configuration.
Findings are tracked in the register; dependency scan limitations are explicit.
Existing controls are observations, not evidence that every bypass is impossible.

An isolated database named with `sealguard_phase9_` was created in the existing
PostgreSQL container for baseline tests. The application database and Docker
volumes were not reset. Test execution disables the embedded worker to avoid
consuming existing jobs. Baseline backend regression: 52 passed, 5 broker tests
skipped, 104.16 seconds. Broker tests must run separately against Mosquitto.
Raw logs live under ignored `data/phase9-security`.

Bandit 1.9.4 found 112 low-severity assert uses, one benchmark-only hardcoded
synthetic password, one non-cryptographic simulator PRNG, and one medium SQL
construction warning. The SQLite query warning was manually inspected: only a
constant cursor clause is concatenated; all client values remain bound parameters.
The PRNG simulates faults and is not used for credentials. These are triaged
context findings, not blanket suppressions. Production invariants must still not
depend on assertions; assert sites require per-site review before release.

Performance, restore, broker abuse, authorization matrix, coverage and final
regression experiments remain required in subsequent milestones. No final
security or Phase 10 readiness conclusion has been reached.
