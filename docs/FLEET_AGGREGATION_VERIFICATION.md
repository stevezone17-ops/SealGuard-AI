# Fleet pagination and aggregation verification

The dedicated fleet uses PostgreSQL paging, literal substring searching, condition filtering and deterministic sorting with UUID tie-breaks. Returned totals count the entire matching workspace query. Existing cursor-based asset endpoints remain compatible. The executive overview now uses database-wide counts rather than first-page lengths. Job counts remain actor scoped.

Conditions use the latest stored twin snapshot and default to insufficient_data when absent. Freshness counts every configured sensor using its last stored event timestamp; recent, delayed and never-seen states are separate. These timestamps do not establish physical connectivity or measurement validity. Summaries include all stored alert and maintenance states.

Indexes cover workspace/name/date sorting, latest asset snapshots, alert/work-order state, and telemetry workspace/sensor timestamps. Substring search scans the selected workspace; no unmeasured large-scale search SLA is claimed. The additive migration preserves all records. Alembic reports no schema drift.

A synthetic 125-asset workspace verified disjoint pages, searching, escaped SQL wildcard characters, reverse sorting, 60 normal snapshots, 65 insufficient-data assets, five recorded alerts and one work order. Three configured sensors verified recent/delayed/never-seen counts. SQL counts matched API totals and a different workspace remained empty. Browser tests created 22 synthetic assets and verified server page movement and search on desktop and mobile.

Ten bounded local measurements (authorization and connection checkout included): page query median 29.3 ms, p95 49.1 ms; summary median 65.3 ms, p95 88.6 ms. Conditions: same-machine PostgreSQL, synthetic records, uncontrolled cache state. Raw results: ignored data/phase7-fleet-benchmark.json. These are development measurements, not industrial statistics or deployment capacity guarantees.
