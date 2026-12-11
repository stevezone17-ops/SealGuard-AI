# Technology stack

Use Python 3.12, FastAPI and Pydantic for typed contracts. Uvicorn hosts the ASGI service, and Pytest and Ruff verify it. Use Node.js 22 LTS, Next.js App Router, strict TypeScript and Tailwind CSS for the interface. Use npm lockfiles and pinned Python dependencies in CI. GitHub Actions runs checks on supported changes. Playwright verifies critical browser journeys. Later stack choices for simulation, storage, queues and ML depend on measured requirements.
