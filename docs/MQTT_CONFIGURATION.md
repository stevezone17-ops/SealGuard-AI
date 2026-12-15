# Local MQTT configuration

The broker uses Eclipse Mosquitto 2.0.22 and the client uses Paho 2.1.0 with
MQTT 3.1.1. Set SEALGUARD_MQTT_USERNAME and SEALGUARD_MQTT_PASSWORD in the
environment, then run `docker compose -f simulation/compose.yml up -d`.
Host traffic is bound to 127.0.0.1:18883 and anonymous access is disabled.
For native Windows, create a Mosquitto password file using the interactive
mosquitto_passwd command and point password_file at it. Change the listener
to `listener 18883 127.0.0.1`. Remote connections require authenticated TLS.

For the disposable Compose broker, set SEALGUARD_TEST_MQTT_RESTART=1
and run the integration suite with SEALGUARD_TEST_MQTT=1. It stops and
restarts the broker three times, checks status, waits for SUBACK and
checks one duplicate each cycle. Windows observations from restart
command to both clients ready were 1094, 625 and 671 ms. Subscriber
disconnect-to-SUBACK durations were 1516, 1000 and 1000 ms.
