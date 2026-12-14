# Telemetry ingestion

MQTT and the in-process simulator share a bounded queue. Validate the JSON
contract and topic identity and reject timestamps over ten seconds in the
future. The latest view uses event time. Late events increment a counter.
An 8192-entry recent identity cache absorbs hot redelivery. Reports expose
latency and bounded counters. Shutdown disconnects the producer and drains
the queue.
