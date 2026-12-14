# MQTT topics

Telemetry travels on sealguard/v1/assets/{asset_id}/telemetry with QoS 1.
Messages are version 1 JSON and are capped at 4096 bytes. A publish return
value means Paho queued the message. At-least-once delivery can repeat
messages. Ingestion owns application deduplication. Keepalive is 15 seconds
and reconnection backoff is bounded at 16 seconds.
