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

## Dashboard review preview

From PowerShell:

```powershell
Set-Location D:\SealGuard-AI
.\scripts\start-dashboard-review.ps1
```

Open http://127.0.0.1:3190/account/login. Backend readiness is at
http://127.0.0.1:8190/ready.

An explicitly supplied `SEALGUARD_DATABASE_URL` takes precedence. Otherwise the
launcher discovers the single running SealGuard Compose PostgreSQL container,
reads its existing credentials in memory and uses its actual loopback host port
(currently 15436). It does not print or persist the credentials, create a database,
run migrations or start Docker. If discovery is ambiguous, specify the existing
container explicitly:

```powershell
.\scripts\start-dashboard-review.ps1 -PostgresContainer sealguard-phase6-verification-postgres-1
```

Start the existing container through Docker Desktop first if it is stopped.
The launcher reuses a healthy preview; occupied unhealthy ports produce an error
without terminating their processes. New preview processes are checked for HTTP
availability and PostgreSQL readiness before startup is reported as successful.
