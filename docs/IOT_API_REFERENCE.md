# IoT API

The prefix /api/v1/iot exposes status, health, assets, asset snapshots and
sensor metadata. The stream route sends full bounded snapshots as SSE at
one-second intervals and closes each connection after one minute. EventSource
can reconnect automatically. The stream admits at most eight clients.
