# Asset fleet interface

The dedicated authenticated fleet searches, filters, sorts and pages in PostgreSQL. Pages contain 20 records, with full matching counts and UUID tie-breaks. Search treats SQL wildcard characters literally. Recorded conditions come from the latest stored snapshot and remain insufficient_data when absent. Open asset details for actual metadata, components, readings and associated histories.

The older account console retains its bounded client-side ten-row table for compatibility; it is not the scalable fleet interface and its local search is explicitly page bounded. Workspace overview totals use independent full database aggregates. Permissions remain enforced by the backend. See FRONTEND_ROUTE_MAP.md and FLEET_AGGREGATION_VERIFICATION.md.
