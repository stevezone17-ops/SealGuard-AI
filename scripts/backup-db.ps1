param([Parameter(Mandatory)][string] $Destination,
      [string] $PostgresContainer,
      [ValidatePattern('^[a-zA-Z0-9_]{1,63}$')][string] $SourceDatabase)
. "$PSScriptRoot/common.ps1"
. "$PSScriptRoot/postgres-target.ps1"
$resolved = Resolve-PostgresTarget $PostgresContainer
$user = $resolved.User
$db = if ($SourceDatabase) {$SourceDatabase} else {$resolved.Database}
$container = $resolved.Container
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
