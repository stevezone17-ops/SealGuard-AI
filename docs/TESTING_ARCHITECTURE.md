# Testing architecture

Backend and ML tests use explicit source roots and a separately migrated
PostgreSQL test database. The embedded worker is disabled globally during the
combined run; worker-specific tests provide their own controlled lifecycle.
SQLite tests use temporary paths. Broker tests use a separate loopback Mosquitto
instance. Browser tests use dedicated ports and must not reuse the review server.

`backend/requirements-test.txt` pins Hypothesis, coverage.py and pytest-cov.
Install these in an isolated test environment alongside runtime requirements.
`test_properties.py` uses 40 deterministic Hypothesis examples, no timing deadline,
finite numerical values and the complete strict sequence range. It verifies
serialization, duplicate handling, topic isolation and future-event rejection.
Failure tests use a closed port and synthetic transactions, never user data.

Measure coverage with both test trees and branch tracking; report missing modules
instead of excluding difficult code. Real-artifact tests are separate from tiny
software fixtures. Browser/Axe results cannot complete human accessibility review.
