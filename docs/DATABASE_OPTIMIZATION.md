# Database query analysis

Actual EXPLAIN ANALYZE of the workspace-scoped recommendation read used
`uq_recommendation_evidence` via Index Scan. The one-row fixture execution took
0.031 ms inside PostgreSQL, planning 0.093 ms. Client SQL latency includes the
connection/driver round trip and is reported separately.

No index was added: existing workspace/time indexes already cover the inspected
access pattern. A one-row fixture does not establish production-scale selectivity
or prove absence of N+1 queries. Extra indexes would add write/storage cost without
evidence. Large-scale query plans remain a deployment validation gap.
