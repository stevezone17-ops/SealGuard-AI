# Database reliability

PostgreSQL connections use pre-ping, a five-second statement timeout, three-second
connect timeout and bounded pool capacity. Transactions own writes; jobs use
leases/fencing. Readiness checks the current migration revision and fails closed
when unavailable. SQLite research persistence remains distinct and uses WAL.

Backup/restore scripts now accept an explicit existing PostgreSQL container and
derive its configured user/database without displaying its environment. Default
Compose discovery remains available. No server, credential or volume is created
or reset. Restore requires a new `restore_` database and verified source SHA-256;
it is single-transaction and refuses the configured application database.
