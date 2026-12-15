# Database migrations

Set SEALGUARD_DATABASE_URL, change to backend, and run `python -m alembic upgrade head`. Use `python -m alembic check` to detect metadata drift. Downgrade destroys application tables and is intended for disposable verification databases. PostgreSQL DDL is transactional.
