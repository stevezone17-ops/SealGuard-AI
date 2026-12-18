# Resolve an existing container without printing its environment or credentials.
function Resolve-PostgresTarget([string] $PostgresContainer) {
    if (!$PostgresContainer) {
        $compose = Join-Path $ProjectRoot 'simulation/compose.postgres.yml'
        $PostgresContainer = (Invoke-Checked 'docker' @('compose','-f',$compose,'ps','-q','postgres')).Trim()
    }
    if (!$PostgresContainer) { throw 'Specify an existing -PostgresContainer.' }
    $raw = docker inspect $PostgresContainer 2>$null
    if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect PostgreSQL container.' }
    $item = ($raw | ConvertFrom-Json)[0]
    $settings = @{}
    foreach ($entry in $item.Config.Env) {
        $pair = $entry -split '=',2
        $settings[$pair[0]] = $pair[1]
    }
    if (!$item.State.Running -or !$settings.POSTGRES_USER -or !$settings.POSTGRES_DB) {
        throw 'Expected a running configured PostgreSQL container.'
    }
    [pscustomobject]@{
        Container = $item.Id
        User = $(if ($env:SEALGUARD_POSTGRES_USER) { $env:SEALGUARD_POSTGRES_USER } else { $settings.POSTGRES_USER })
        Database = $(if ($env:SEALGUARD_POSTGRES_DB) { $env:SEALGUARD_POSTGRES_DB } else { $settings.POSTGRES_DB })
    }
}
