# Database architecture

```mermaid
flowchart LR
  Configuration --> Engine
  Engine --> Pool
  Pool --> PostgreSQL
  Request --> Session --> Pool
  Health --> Pool
```

Use one engine per application process. The pool allows five normal
connections and five overflow connections. Checkout validates stale
connections and waits at most five seconds for a slot. Session operations
use explicit transaction boundaries. Dispose the engine at shutdown.
