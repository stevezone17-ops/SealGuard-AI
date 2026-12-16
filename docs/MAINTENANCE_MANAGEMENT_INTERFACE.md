# Maintenance management interface

Dedicated maintenance now supports eligible assignee, priority, timezone-aware schedule/due dates, notes, completion actor/time/information and persisted activity. Configuration roles manage assignment and scheduling. Assigned operators can perform permitted status/notes/completion updates. Viewers cannot mutate. Backend assignment validates active authorized membership, and status transitions reject reopening terminal records.

Legacy records are preserved; missing historical completion timestamps are labeled not recorded rather than treated as proof of unfinished work. The older console retains basic creation/status actions for compatibility. See MAINTENANCE_WORKFLOW_VERIFICATION.md for migrations and authorization tests, and DASHBOARD_USER_GUIDE.md for user workflow. No physical maintenance instructions are generated from synthetic research alerts.
