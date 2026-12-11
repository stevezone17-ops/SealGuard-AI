# ADR 0001 · Independent web and API services

Accepted for Phase 1. Next.js serves the interface and FastAPI owns Python contracts and future integration seams. A single Next.js application would simplify service deployment but move Python integration behind another boundary later. Separation adds a local process and a connectivity failure mode, which the dashboard must display.
