# IoT testing strategy

Python fixtures cover schema validation, queue capacity, event ordering,
SQLite recovery, replay cadence, lifecycle and alerts. Browser tests exercise
live simulation controls and charts with Axe accessibility verification.
The separate MQTT job starts Mosquitto and exercises authenticated
publish/subscribe. CI retains no restricted image or model artifacts.
