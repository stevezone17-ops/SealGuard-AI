# Industrial IoT architecture

```mermaid
flowchart LR
  Simulator --> MQTT[Local MQTT broker]
  Replay --> MQTT
  MQTT --> Validate[Validation and bounded queue]
  Validate --> Store[SQLite history]
  Store --> Twin[Read-only twin and alerts]
  Twin --> API[FastAPI snapshots and SSE]
  API --> Dashboard[Next.js dashboard]
```

MQTT QoS 1 permits redelivery. Use run, asset, sensor and sequence as the application identity. [OASIS MQTT 3.1.1](https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html)
