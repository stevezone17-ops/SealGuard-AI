# Backup and restore

Store dumps outside Git with restricted filesystem access: they contain private
data. Preserve SHA-256 separately and encrypt/off-host replicate through an
operator-managed backup system before deployment. A checksum is not encryption
or protection against an attacker who can replace both dump and checksum.

```powershell
./scripts/backup-db.ps1 -Destination D:\backups\new-sealguard.dump -PostgresContainer sealguard-phase6-verification-postgres-1
./scripts/restore-db.ps1 -Source D:\backups\new-sealguard.dump -Database restore_dr_trial -Sha256 <recorded-sha256> -PostgresContainer sealguard-phase6-verification-postgres-1
```

Create the destination parent directory first. Backup refuses existing paths;
restore refuses existing database names via createdb. Review restored rows,
migration revision, authorization and artifact availability before any operator
cutover. Scripts do not automatically cut over or delete failed restore databases.
PostgreSQL dumps do not back up model files or SQLite; preserve those separately.
