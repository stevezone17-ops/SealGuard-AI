param([Parameter(Mandatory)][string] $PostgresContainer,
      [Parameter(Mandatory)][ValidatePattern('^sealguard_phase9_[a-f0-9]{32}$')][string] $SourceDatabase)
. "$PSScriptRoot/common.ps1"
. "$PSScriptRoot/postgres-target.ps1"
$resolved = Resolve-PostgresTarget $PostgresContainer
$output = Join-Path $ProjectRoot 'data/phase9-security'
$dump = Join-Path $output ('recovery-' + [guid]::NewGuid().ToString('N') + '.dump')
$restore = 'restore_p9_' + [guid]::NewGuid().ToString('N')
$watch = [Diagnostics.Stopwatch]::StartNew()
& "$PSScriptRoot/backup-db.ps1" -Destination $dump -PostgresContainer $PostgresContainer -SourceDatabase $SourceDatabase | Out-Null
$backupMs = $watch.Elapsed.TotalMilliseconds
$hash = (Get-FileHash -LiteralPath $dump -Algorithm SHA256).Hash
$watch.Restart()
& "$PSScriptRoot/restore-db.ps1" -Source $dump -Database $restore -Sha256 $hash -PostgresContainer $PostgresContainer | Out-Null
$restoreMs = $watch.Elapsed.TotalMilliseconds
# Compare ordered content fingerprints of every public table, not just row counts.
$tables = (Invoke-Checked 'docker' @('exec',$resolved.Container,'psql','-U',$resolved.User,'-d',$SourceDatabase,'-Atc',
    "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename")).Trim() -split '\r?\n'
foreach ($table in $tables) {
    if ($table -notmatch '^[a-z_]+$') { throw 'Unexpected table identifier.' }
    $sql = "SELECT count(*),md5(COALESCE(string_agg(row_to_json(t)::text, ',' ORDER BY row_to_json(t)::text),'')) FROM public.$table t"
    $before = Invoke-Checked 'docker' @('exec',$resolved.Container,'psql','-U',$resolved.User,'-d',$SourceDatabase,'-Atc',$sql)
    $after = Invoke-Checked 'docker' @('exec',$resolved.Container,'psql','-U',$resolved.User,'-d',$restore,'-Atc',$sql)
    if ($before -ne $after) { throw "Restore content mismatch: $table" }
}
$rejected = $false
try {
    & "$PSScriptRoot/restore-db.ps1" -Source $dump -Database $restore -Sha256 ('0' * 64) -PostgresContainer $PostgresContainer | Out-Null
} catch { $rejected = $_.Exception.Message -like '*SHA-256 mismatch*' }
if (!$rejected) { throw 'Corrupt backup verification did not fail closed.' }
@{source=$SourceDatabase;restored=$restore;backup_ms=$backupMs;restore_ms=$restoreMs;
  bytes=(Get-Item -LiteralPath $dump).Length;sha256=$hash;tables_verified=$tables.Count;
  corrupt_digest_rejected=$rejected;recorded_at=[DateTime]::UtcNow.ToString('o')} |
  ConvertTo-Json | Set-Content (Join-Path $output 'recovery-verified.json')
Write-Output "Verified $($tables.Count) restored table fingerprints and corrupt-digest rejection."
