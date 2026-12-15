# IoT development guide

From the repository root in Windows PowerShell:

```powershell
.\scripts\setup.ps1
.\scripts\run-iot.ps1
```

Open http://127.0.0.1:3000/dashboard/digital-twin. This starts the
in-process transport. To use MQTT, set SEALGUARD_MQTT_USERNAME and
SEALGUARD_MQTT_PASSWORD in the environment, then run:

```powershell
.\scripts\start-mqtt.ps1
.\scripts\run-iot.ps1 -Mqtt
```

In a second terminal use `.\scripts\start-simulator.ps1 -Scenario combined -Assets 2`.
Run `.\scripts\run-scenario.ps1` for the offline benchmark. With the local broker
running and matching credentials, run `.\scripts\replay-telemetry.ps1 -Channel TS1 -Cycle 1`.
Stop the broker with `.\scripts\stop-mqtt.ps1` after stopping the app.

On Linux and macOS install backend/requirements.txt into a Python 3.12
environment. From backend run `python -m uvicorn app.main:app --host 127.0.0.1`.
From frontend run `npm ci` and `npm run dev -- --hostname 127.0.0.1`.
Use Docker Compose with simulation/compose.yml and set
SEALGUARD_MQTT_ENABLED=true for authenticated MQTT. From backend run
`python -m app.services.iot_experiment` or
`python -m app.services.replay ../data/raw/hydraulic TS1 1`.
