# IoT troubleshooting

An empty dashboard before a run is expected. If the stream reconnects,
check the API and the eight-stream limit. If MQTT is offline, verify Docker
is running, credentials match the broker environment and the port is bound
to loopback. Use the in-process mode to isolate application issues.
A stale twin can result from paused emissions, communication loss or the
end of a run. Inspect the IoT status counters for rejected, duplicate events
and backpressure. Local database history expires on service restart
according to the configured retention period.
