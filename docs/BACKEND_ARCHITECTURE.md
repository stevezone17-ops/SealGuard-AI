# Backend architecture

```mermaid
flowchart LR
  Router --> Schemas
  Router --> Services
  Services --> Repositories
  Repositories --> PostgreSQL
  Services --> Inference[Existing ML and visual inference]
  IoT --> Research[SQLite research store]
```

FastAPI owns request parsing. Services own business decisions and repositories
own persistence. The PostgreSQL layer uses synchronous SQLAlchemy sessions
with psycopg. FastAPI sync endpoints run blocking work in its thread pool.
Existing inference and IoT contracts are preserved. The PostgreSQL application
schema and repositories are introduced in later milestones.
