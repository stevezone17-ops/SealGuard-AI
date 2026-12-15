param([Parameter(Mandatory)][string] $Source,
      [Parameter(Mandatory)][ValidatePattern('^restore_[a-z0-9_]{1,40}$')][string] $Database,
      [Parameter(Mandatory)][ValidatePattern('^[a-fA-F0-9]{64}$')][string] $Sha256)
. "$PSScriptRoot/common.ps1"
$path = (Resolve-Path -LiteralPath $Source).Path
if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $Sha256) {
    throw 'Backup SHA-256 mismatch.'
}
if ($Database -eq $env:SEALGUARD_POSTGRES_DB) { throw 'Use a separate restore database.' }
$compose = Join-Path $ProjectRoot 'simulation/compose.postgres.yml'
$user = if ($env:SEALGUARD_POSTGRES_USER) {$env:SEALGUARD_POSTGRES_USER} else {'sealguard'}
$container = (Invoke-Checked 'docker' @('compose','-f',$compose,'ps','-q','postgres')).Trim()
if (!$container) { throw 'Start PostgreSQL before restoring a backup.' }
$temporary = '/tmp/sealguard-' + [guid]::NewGuid().ToString('N') + '.dump'
try {
    Invoke-Checked 'docker' @('cp',$path,"${container}:${temporary}")
    Invoke-Checked 'docker' @('exec',$container,'pg_restore','--list',$temporary) | Out-Null
    Invoke-Checked 'docker' @('exec',$container,'createdb','-U',$user,$Database)
    Invoke-Checked 'docker' @('exec',$container,'pg_restore','-U',$user,'-d',$Database,
        '--exit-on-error','--single-transaction',$temporary)
} finally {
    Invoke-Checked 'docker' @('exec',$container,'rm','-f',$temporary)
}
