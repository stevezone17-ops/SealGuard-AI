# Database schema

All workspace-owned rows carry workspace_id and a surrogate UUID. Composite foreign keys enforce ownership for assets, sensors, runs, inspections and model references. Telemetry deduplicates by workspace/run/sensor/sequence. Timestamps use timestamptz. Existing PostgreSQL and SQLite data is preserved.

Phase 7 completion adds indexed fleet reads, operational maintenance fields, work_order_activity and sensor_thresholds. Fleet indexes cover workspace/name/date sorting, latest asset snapshots, alert/order states and sensor event timestamps. Literal substring search remains a bounded workspace scan; no large-scale production query SLA is claimed.

Work orders retain all original columns and add assignee_id, priority (default normal), nullable schedule/due timestamps, notes, completion information, completing actor/time. The schedule check rejects due dates before schedules. Assignees reference users and are validated as active authorized workspace members at assignment time. This preserves historical actor references if membership later changes. Activity is appended transactionally and remains workspace/order scoped.

Sensor thresholds are versioned records with sensor/asset/workspace composite ownership, inherited units, bounds, actor, source note and recording time. Bounds are ordered and finite at the API. Empty bounds record a cleared reference. These chart references do not modify frozen research model/alert thresholds.

The migration chain extends the previous head with p7_fleet_indexes, p7_maintenance_workflow and p7_sensor_thresholds. Readiness resolves the current Alembic head rather than pinning an obsolete revision. An isolated upgrade rehearsal verifies legacy work-order preservation and schema drift. No migration erases existing application records; downgrades that remove new columns are not a data-preserving rollback strategy and should not be used on operational data.
