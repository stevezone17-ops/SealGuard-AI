# Frontend development guide

Start from `D:\SealGuard-AI` with the existing environment, run `scripts/run-backend.ps1`, and use a second terminal for `scripts/frontend.ps1`. The frontend defaults to port 3000 and the backend to port 8000. Select authenticated mode with `SEALGUARD_APPLICATION_MODE=postgresql` and configure the authorized database connection in process environment. Research mode remains the default.

## Phase 7 frontend verification

Run `npm.cmd run lint`, `npm.cmd run typecheck`, `npm.cmd test`, `npm.cmd run build`, then `npm.cmd run test:e2e` from frontend. The build must produce `.next/BUILD_ID` before browser startup. PostgreSQL browser tests additionally require the existing migrated test database and `SEALGUARD_APPLICATION_MODE=postgresql`; research tests use the default mode. See [completion report](PHASE_7_COMPLETION.md) for Windows startup and actual verification results.
