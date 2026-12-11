# System architecture

Phase 1 serves a portfolio visitor or engineering reviewer through a Next.js interface and a FastAPI service. The service boundary keeps UI rendering independent of Python service logic. Phase 1 uses read-only status endpoints and has no persistence. Later phases add independent data and inference paths.

```mermaid
flowchart LR
  Reviewer --> Browser
  Browser --> Next[Next.js]
  Next --> API[FastAPI]
  API -. future .-> Worker
  Worker -. future .-> Store[Artifact storage]
```

```mermaid
flowchart TD
  Layout --> Navigation
  Layout --> Pages
  Pages --> Client[Typed API client]
  Client --> Router
  Router --> Service[Status service]
  Service --> Settings
  Router --> Schemas
```

## Future data processing

An edge adapter will send timestamped, typed measurements with asset and sensor identifiers, units, sequence IDs and quality flags. Ingestion will validate the schema and quarantine malformed records. Queue consumers will deduplicate by source and sequence, track late arrivals and build versioned windows. A future relational store will hold assets, inspections, run metadata and alerts, keyed by stable IDs. Large images and model files belong in object storage with manifest hashes. The twin will consume scenarios through a separate simulation adapter and mark all outputs with scenario, provenance and simulation time.

```mermaid
flowchart LR
  Sensor --> Validate
  Validate --> Queue
  Validate --> Quarantine
  Queue --> Raw[Raw events]
  Raw --> Windows[Versioned windows]
  Scenario --> Twin[Simulation adapter]
  Twin --> Simulated[Simulation outputs]
```

```mermaid
flowchart LR
  Manifest --> Split[Grouped splits]
  Split --> Train
  Train --> Validate[Validation and threshold selection]
  Validate --> Test[Held-out evaluation]
  Test --> Review
  Review --> Register[Versioned artifact]
```

```mermaid
flowchart LR
  Input --> Check[Schema and quality checks]
  Check --> Transform
  Transform --> Infer[Versioned model]
  Infer --> Explain
  Explain --> Review[Human review]
  Check --> Reject[Actionable validation error]
```

Deploy UI and API independently behind HTTPS in a future hosted environment. Phase 1 binds locally by default. The browser uses a configured frontend origin, and direct API callers remain subject to server-side validation. CORS is a browser control. Later trust boundaries include authenticated ingestion, scoped operator access and artifact integrity checks. Errors expose a stable code and request identifier. Internal exceptions stay in service logs without request payloads or secrets.
