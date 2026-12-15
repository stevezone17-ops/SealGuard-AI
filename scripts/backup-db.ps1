param([Parameter(Mandatory)][string] $Destination)
. "$PSScriptRoot/common.ps1"
$compose = Join-Path $ProjectRoot 'simulation/compose.postgres.yml'
$user = if ($env:SEALGUARD_POSTGRES_USER) {$env:SEALGUARD_POSTGRES_USER} else {'sealguard'}
$db = if ($env:SEALGUARD_POSTGRES_DB) {$env:SEALGUARD_POSTGRES_DB} else {'sealguard'}
$container = (Invoke-Checked 'docker' @('compose','-f',$compose,'ps','-q','postgres')).Trim()
if (!$container) { throw 'Start PostgreSQL before creating a backup.' }
$target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destination)
if (Test-Path -LiteralPath $target) { throw 'Choose a new backup path.' }
$temporary = '/tmp/sealguard-' + [guid]::NewGuid().ToString('N') + '.dump'
try {
    Invoke-Checked 'docker' @('exec',$container,'pg_dump','-U',$user,'-d',$db,'-Fc','-f',$temporary)
    Invoke-Checked 'docker' @('exec',$container,'pg_restore','--list',$temporary) | Out-Null
    Invoke-Checked 'docker' @('cp',"${container}:${temporary}",$target)
    Get-FileHash -LiteralPath $target -Algorithm SHA256
} finally {
    Invoke-Checked 'docker' @('exec',$container,'rm','-f',$temporary)
}
