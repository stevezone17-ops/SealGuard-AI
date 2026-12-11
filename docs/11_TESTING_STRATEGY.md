# Testing strategy

Backend contracts use HTTPX's ASGI transport to exercise FastAPI request routing, schema validation and sanitized errors. Ruff enforces formatting and lint rules. Frontend unit tests exercise the API client, connection state and loading announcement. Playwright runs each navigation smoke test against the production build with a real FastAPI process at desktop and mobile sizes. Axe checks WCAG 2 A and AA rules on the landing and overview pages within each smoke run.

Run `scripts/test.ps1` for all gates. On Linux and macOS, run Ruff and Pytest with `backend/.venv/bin/python` from the backend directory, then run `npm run lint`, `npm run typecheck`, `npm test` and `npm run build` from the frontend directory. Install Chromium with `npx playwright install chromium`. Set `SEALGUARD_TEST_PYTHON` to the virtual environment Python's absolute path before `npm run test:e2e`. CI provisions browser OS dependencies.

Browser checks cover layout overflow, navigation, live API status and basic accessibility. Automated accessibility checks complement manual review. There are no model-quality tests in Phase 1.
