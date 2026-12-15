# Telemetry visualization

Research mode preserves SSE transport, reconnect states, ingestion latency and stale measurement warnings. Synthetic and historical benchmark replay provenance remain prominently labeled. Chart refresh is bounded to two seconds and 200 server-returned samples. Pause stops historical refresh while connection monitoring continues. The selected time range is sent to the existing API.

Sensor comparison makes a separate bounded query and renders a separate unit axis. It does not normalize incompatible measurements. All nine supported sensors remain selectable. API errors retain explicit failure messages. PostgreSQL workspace history remains authenticated and uses the selected asset and sensor identifier; no synthetic stream is inserted into database history.
