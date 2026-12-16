# Authenticated module and asset detail guide

Database mode now provides dedicated workspace module routes and asset detail pages; the account console remains available at /dashboard. See [route map](FRONTEND_ROUTE_MAP.md) for all paths. Research modules redirect to workspace administration in database mode, and database pages reject research mode.

Each page verifies the session and current workspace grant on the server. Every data endpoint independently enforces the workspace grant. Changing workspace remounts client state. The asset overview reads actual components, configured sensors, latest stored event per sensor, twin snapshots, alerts, work orders and associated inference histories. Related histories are capped at 50; timestamps, quality and provenance remain visible. Missing component and inference associations are reported as absent rather than inferred.

Inference endpoints accept an optional asset identifier and validate its workspace ownership before persisting the association. Existing unassociated history remains intact. Sensor creation remains restricted to configuration roles. API tests verify real PostgreSQL records and cross-workspace asset rejection; browser tests navigate all authenticated modules and configure a sensor on desktop/mobile.
