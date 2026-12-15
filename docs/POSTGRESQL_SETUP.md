# Local PostgreSQL setup

Use the existing Docker Desktop installation with its data on D:. Set
SEALGUARD_POSTGRES_PASSWORD to a local secret. Start the database with
`.\scripts\start-postgres.ps1` and stop with
`.\scripts\stop-postgres.ps1`. The persistent named volume survives stop.
Mosquitto remains independently configured.

PostgreSQL 17.12 is pinned to the official Debian Trixie image. The
default binding is 127.0.0.1:15432. Override the host port with
SEALGUARD_POSTGRES_PORT. Supply the app database URL separately.
[Official PostgreSQL image](https://hub.docker.com/_/postgres)
