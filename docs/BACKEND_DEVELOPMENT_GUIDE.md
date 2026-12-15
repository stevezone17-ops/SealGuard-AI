# Backend development guide

Set a local strong SEALGUARD_POSTGRES_PASSWORD and a matching
SEALGUARD_DATABASE_URL, as shown in backend/.env.example. From the repository root:

```powershell
.\scripts\setup.ps1
.\scripts\start-postgres.ps1
.\scripts\migrate-db.ps1
$env:SEALGUARD_APPLICATION_MODE = 'postgresql'
.\scripts\dev.ps1
```

Open http://127.0.0.1:3000/account/register. Use `scripts/test-backend.ps1`
for backend checks. Set SEALGUARD_TEST_DATABASE_URL for real database tests.
The Linux/macOS equivalents use Docker Compose, `python -m alembic upgrade head`
from backend and Uvicorn plus the frontend Next.js dev server.
