# Backup and recovery

```powershell
$backup = .\scripts\backup-db.ps1 -Destination .\data\sealguard.dump
.\scripts\restore-db.ps1 -Source .\data\sealguard.dump -Database restore_verification -Sha256 $backup.Hash
```

Verify the SHA-256 through a separate trusted record. The restore command
creates a fresh named database and fails if that database already exists.
The local rehearsal restored 26 public tables, including Alembic revision
d0d70b56f617. Store backup files outside Git with restricted access and
set retention according to the data owner’s requirements.
