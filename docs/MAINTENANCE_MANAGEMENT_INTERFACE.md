# Maintenance management interface

The existing asset-scoped work order API supports creation with title and asset identifier. The table shows actual status and timestamp, with bounded-page search and filtering. Open orders can start or cancel; in-progress orders can close or cancel. Closed/canceled orders expose no further mutation. Configuration controls require owner/admin/engineer UI roles and backend authorization remains mandatory.

The schema has no assignee, priority, due date or scheduling field. Those capabilities are unavailable; the interface does not fabricate persistence. Original records remain expandable for audit inspection.
