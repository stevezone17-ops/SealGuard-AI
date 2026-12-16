# Frontend route map

Research mode retains /dashboard and /dashboard/{research-module}. Authenticated database mode has dedicated routes under /dashboard/workspaces/{workspace UUID}/:

| Route | Interface |
|---|---|
| overview | Executive workspace overview |
| assets | Asset fleet and creation |
| assets/{asset UUID} | Asset metadata, components, sensor configuration, latest readings and related histories |
| telemetry | Asset selection and stored telemetry |
| twin | Asset selection and persisted digital twin snapshots |
| predictions | Stored prediction history |
| inspections | Stored visual inspection metadata |
| alerts | Alert evidence, acknowledgement and event history |
| maintenance | Work orders |
| reports | Actor-scoped report jobs and export |
| jobs | Actor-scoped background jobs |

/dashboard retains account and workspace administration plus the existing console for compatibility. Research module URLs redirect to workspace administration in database mode. Database routes require a validated session and backend workspace grant; they are unavailable in research mode. Changing workspace remounts module state. All asset detail sources are PostgreSQL-backed, with explicitly bounded related histories. Inference history is associated only when its inspection record actually carries the selected asset identifier; earlier unassociated records remain in workspace history.
