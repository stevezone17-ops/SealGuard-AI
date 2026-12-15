# Entity relationships

```mermaid
erDiagram
  USERS ||--o{ SESSIONS : owns
  USERS ||--o{ MEMBERSHIPS : joins
  WORKSPACES ||--o{ MEMBERSHIPS : includes
  ROLES ||--o{ MEMBERSHIPS : grants
  ROLES ||--o{ ROLE_PERMISSIONS : maps
  PERMISSIONS ||--o{ ROLE_PERMISSIONS : maps
  WORKSPACES ||--o{ FACILITIES : owns
  FACILITIES ||--o{ PRODUCTION_LINES : groups
  PRODUCTION_LINES |o--o{ ASSETS : groups
  ASSETS ||--o{ COMPONENTS : contains
  ASSETS ||--o{ SENSORS : measures
  ASSETS ||--o{ TELEMETRY : produces
  SENSORS ||--o{ TELEMETRY : describes
  SIMULATION_RUNS ||--o{ TELEMETRY : groups
  ASSETS ||--o{ TWIN_SNAPSHOTS : records
  ASSETS ||--o{ ALERTS : raises
  ALERTS ||--o{ ALERT_EVENTS : records
  ASSETS ||--o{ WORK_ORDERS : tracks
  ASSETS |o--o{ INSPECTIONS : receives
  INSPECTIONS ||--o{ PREDICTIONS : records
  INSPECTIONS ||--o{ VISUAL_INSPECTIONS : records
  MODEL_METADATA ||--o{ PREDICTIONS : versions
  MODEL_METADATA ||--o{ VISUAL_INSPECTIONS : versions
  WORKSPACES ||--o{ JOBS : owns
  WORKSPACES ||--o{ AUDIT_EVENTS : owns
```
