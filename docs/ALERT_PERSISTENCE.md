# alert persistence

The monitor persists alert identifiers, evidence and open/resolved transitions. PostgreSQL acknowledgment locks the alert row and records the actor once. Every event is attached to its workspace-scoped alert.
