# Development conventions

Use Python 3.12 and Node.js 22 LTS. Use a local virtual environment and exact dependency pins for Python. Commit the npm lockfile and install with npm ci for reproducible frontend installs. Format Python with Ruff and enable strict TypeScript. Store example environment names and safe defaults in version control. Use SEALGUARD_ for backend settings and never put secrets in browser-exposed variables.

Write structured service logs with correlation identifiers. Keep raw payloads, credentials and confidential data out of logs. Run backend contracts and frontend behavior checks before committing changes. Preserve raw data and version derived outputs with manifests and checksums. Keep large datasets and generated model weights in controlled storage outside Git.
