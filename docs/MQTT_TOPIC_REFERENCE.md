# MQTT topics

Telemetry travels on sealguard/v1/assets/{asset_id}/telemetry with QoS 1.
Messages are version 1 JSON and are capped at 4096 bytes. A publish return
value means Paho queued the message. At-least-once delivery can repeat
messages. Ingestion owns application deduplication. Keepalive is 15 seconds
and reconnection backoff is bounded at 16 seconds.

Publishers retain online and stopped status on
sealguard/v1/publishers/{publisher_id}/status. Mosquitto publishes the
retained lost state through the QoS 1 Last Will after an ungraceful
disconnect. A publisher may serve multiple assets. Simulation lifecycle
events use the separate non-retained sealguard/v1/assets/{asset_id}/events
topic. Asset telemetry freshness remains independent of publisher status.
