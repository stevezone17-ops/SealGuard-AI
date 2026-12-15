# Database schema

Workspace-owned rows carry a workspace UUID. Composite foreign keys enforce ownership on asset, sensor, run, inspection and model references. Surrogate UUIDs identify rows. The telemetry natural key enforces one sequence per workspace, run and sensor. Timestamps use PostgreSQL timestamptz.
