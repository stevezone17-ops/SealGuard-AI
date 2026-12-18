# Recovery experiment results

Actual local experiment, 2026-12-18, existing PostgreSQL container, isolated
synthetic `sealguard_phase9_` source and new `restore_p9_` target only:

| Measurement | Observed |
| --- | --- |
| Custom-format backup | 1,414.3205 ms |
| Single-transaction restore | 2,029.2137 ms |
| Dump size | 127,688 bytes |
| Public tables verified | 33 |
| Verification | Counts plus ordered row-content fingerprints identical |
| Invalid SHA-256 | Rejected before restore |

Raw evidence: ignored `data/phase9-security/recovery-verified.json`. Reproduce
with `scripts/test-database-recovery.ps1`, specifying the existing container and
an explicitly prefixed isolated test database. The script does not read or
modify the application database. It preserves experiment dumps/databases for
review. These one-sample timings exclude operator cutover and off-site transfer;
they are not production RTO/RPO estimates.
