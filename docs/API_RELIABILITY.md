# api reliability

Authentication endpoints have a local attempt budget. PostgreSQL has bounded pool, connection and statement timeouts. Job, telemetry and history results have explicit caps. Health live and ready endpoints distinguish process liveness from database reachability.
