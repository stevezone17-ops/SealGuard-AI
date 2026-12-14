# Local MQTT configuration

The broker uses Eclipse Mosquitto 2.0.22 and the client uses Paho 2.1.0 with
MQTT 3.1.1. Set SEALGUARD_MQTT_USERNAME and SEALGUARD_MQTT_PASSWORD in the
environment, then run `docker compose -f simulation/compose.yml up -d`.
Host traffic is bound to 127.0.0.1:18883 and anonymous access is disabled.
For native Windows, create a Mosquitto password file using the interactive
mosquitto_passwd command and point password_file at it. Change the listener
to `listener 18883 127.0.0.1`. Remote connections require authenticated TLS.
