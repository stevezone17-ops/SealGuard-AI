# Disaster recovery

1. Stop new writes through an operator-controlled maintenance process.
2. Identify the last trusted backup and verify its separate digest and provenance.
3. Restore into a new isolated database; never overwrite the active database.
4. Compare schema revision and all table fingerprints/counts; verify authentication,
   workspace boundaries, job leases and required local artifacts.
5. Let the operator approve connection cutover and resume workers only after
   checking for stale leases and duplicate external effects.

The local experiment tests custom-format dumps, restore integrity and corrupted
digest rejection. It does not establish off-site resilience, point-in-time
recovery, encrypted media, multi-host failover or a production RPO/RTO guarantee.
No destructive container interruption is performed against the user database.
