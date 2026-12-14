# Telemetry storage

The backend writes local SQLite under data/iot. WAL supports concurrent reads.
Run, asset, sensor and sequence form the durable deduplication key. Event time
and sensor indexes support bounded newest-first query pages returned in
chronological order. Retention purges old ingestion records at startup.
The JSON telemetry endpoint also supplies a paged export.
