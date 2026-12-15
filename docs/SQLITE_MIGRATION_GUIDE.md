# sqlite migration guide

From backend, run `python -m app.services.import_sqlite /path/to/telemetry.sqlite3 WORKSPACE_UUID` using a trusted operator account with database access. The source is opened in read-only mode. Each 500-row batch commits atomically. Duplicate events are suppressed and rerunning resumes safely.
