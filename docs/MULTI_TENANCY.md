# multi tenancy

Workspace routes require a current PostgreSQL session and a membership scoped by workspace UUID. Cross-workspace guesses receive a generic 404. Domain tables enforce ownership using composite keys. An owner cannot deactivate their account until ownership is transferred.
