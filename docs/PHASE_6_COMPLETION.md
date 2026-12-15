# Phase 6 engineering report

## Verified starting point

Phase 5 PR #6 was merged at 55191afe15ffe7e94379a76920b5c78c05f08140.
The branch started from that commit with a clean working tree. Existing
Phase 5 recorded 180.2 ms MQTT-to-browser median latency, 451.9 ms p95 and
full acceptance of 2,160 simulated samples in the paced trial. Those
historical measurements remain in the Phase 5 report.

The Windows development host used Python 3.12, Node.js 22, Docker Engine
29.7.2 and PostgreSQL 17.12. Docker Desktop's data disk was verified on D:.
The PostgreSQL service binds only to loopback and uses a named data volume.

## Implementation and verification

The app uses pooled SQLAlchemy 2.x connections with psycopg and Alembic
migrations. A real PostgreSQL test checked repeat upgrade, downgrade and
re-upgrade on the disposable verification database. The migration drift
check passed. PostgreSQL rejected an attempted cross-workspace relationship.
Opaque hashed session tokens support logout, expiration and revocation.
Invitation tokens are single-use, expire, and are bound to the invited email.

The scoped API manages assets and sensors, imports Phase 5 SQLite history
read-only, and persists twin snapshots, alert transitions and work orders.
An actual AI4I prediction and a real PatchCore benchmark inspection wrote
workspace history. Raw uploaded images and visual outputs were excluded
from stored metadata. Jobs support bounded reports, exports and synthetic
simulation counts. A real PostgreSQL test reclaimed an expired lease.

The database benchmark inserted 5,000 synthetic rows in 0.8227 seconds.
Fifty scoped history reads had 2.129 ms median and 4.009 ms p95 latency.
The insert measurement excludes commit and transport. The backup rehearsal
verified a SHA-256, restored 26 public tables into a separate database,
and checked the Alembic revision.

## Milestone history

| Push | Scope | Verified commit |
| ---: | --- | --- |
| 1 | PostgreSQL infrastructure | b5dbb8b |
| 2 | Relational schema and migrations | 89d4e45 |
| 3 | Authentication and sessions | a054640 |
| 4 | Workspaces and role isolation | 1e83b1a |
| 5 | Assets, telemetry and SQLite import | 55a97a7 |
| 6 | Twin, alert and work order persistence | 3a76c47 |
| 7 | Model metadata and inference history | 52e690e |
| 8 | Durable jobs and observability | 76d0131 |

## Limits and next phase

The database benchmark is a local bounded workload. Connection budgets,
API telemetry and authentication rate limiting are process-local. PostgreSQL
history is scoped through authenticated endpoints. Phase 5 live SSE and
simulation controls are available in research mode. The PostgreSQL console
focuses on persisted history. The job queue covers report, bounded telemetry
export and synthetic simulation workloads. Managed email delivery,
shared rate limiting and deployment-specific security review remain open.

Operational readiness on physical equipment and hosted infrastructure
remains unverified. Phase 7 requires separate approval.

See the [development guide](BACKEND_DEVELOPMENT_GUIDE.md) for Windows startup,
[database schema](DATABASE_SCHEMA.md) for scope,
[backup rehearsal](BACKUP_RECOVERY.md) for recovery and
[performance benchmark](POSTGRESQL_PERFORMANCE_BENCHMARK.md) for measurement detail.

| 9 | Authenticated frontend integration | 61123b2 |
| 10 | Security, recovery, CI and report | Enclosing commit |

Local verification passed 43 ML tests, nine PostgreSQL integration tests,
five actual MQTT tests and nine frontend unit tests. Two authenticated
browser workflows passed with Axe on desktop and mobile. A previous
concurrent browser run timed out during model loading; final research
regression is recorded in the PR. PostgreSQL migration drift checks passed.
