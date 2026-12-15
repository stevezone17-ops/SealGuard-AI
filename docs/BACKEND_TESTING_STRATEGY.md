# Backend testing strategy

The baseline suite uses SQLite research mode. A separate PostgreSQL CI service runs migrations, checks metadata drift and verifies constraints, authentication, tenant isolation, history, imports and jobs. The PostgreSQL browser suite covers registration, sign-in, workspace creation, asset persistence, accessibility and sign-out. Artifact-backed checks use local trusted model files.
