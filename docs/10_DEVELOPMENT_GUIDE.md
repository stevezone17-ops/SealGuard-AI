# Development guide

Install Python 3.12 and Node.js 22 LTS. Use separate terminals for manual service startup. Use `npm.cmd` on Windows PowerShell so execution does not depend on the npm PowerShell shim. The PowerShell wrapper commands use RemoteSigned for the invoked process only.

## Windows scripts

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/setup.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/dev.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/test.ps1 -BrowserChannel msedge
```

`scripts/dev.ps1` accepts `-BackendPort` and `-FrontendPort`. Its child logs are written under `artifacts/dev`. Use `scripts/backend.ps1` and `scripts/frontend.ps1` for independent foreground sessions. Stop the sessions with Ctrl+C.

## Windows manual

Terminal 1, from the repository root:

```powershell
python.exe -m venv backend/.venv
Set-Location backend
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Terminal 2, from the repository root:

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

## Linux and macOS manual

Terminal 1, from the repository root:

```sh
python3.12 -m venv backend/.venv
cd backend
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Terminal 2, from the repository root:

```sh
cd frontend
npm ci
npm run dev
```

The default browser URL is http://127.0.0.1:3000. The frontend server defaults to http://127.0.0.1:8000 for API requests. Set `SEALGUARD_API_URL` or use `frontend/.env.local` when the API port changes. Copy example configuration only when overriding defaults. See [API usage](API_USAGE.md).

## Diagnosing startup

Verify both runtime versions and check whether the requested ports are already bound. If the dashboard reports an unavailable backend, query the configured API URL at `/health` and verify `/api/v1/status`. Use the process output or logs to troubleshoot failed startup. For certificate errors use the platform trust store and a verified issuer chain.
