param([int] $Port=3190, [int] $ApiPort=8190, [string] $PostgresContainer)
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Assert-FrontendSetup
$previousDatabase=$env:SEALGUARD_DATABASE_URL
if (!$env:SEALGUARD_DATABASE_URL) {
    # Read existing Docker configuration in memory; never print or persist secrets.
    if (!$PostgresContainer) {
        $candidates=@(docker ps --filter 'label=com.docker.compose.service=postgres' --format '{{.Names}}' | Where-Object { $_ -like '*sealguard*' })
        if ($LASTEXITCODE -ne 0 -or $candidates.Count -ne 1) {
            throw 'Supply -PostgresContainer for the existing database, or set SEALGUARD_DATABASE_URL. No database was created.'
        }
        $PostgresContainer=$candidates[0]
    }
    $inspection=docker inspect $PostgresContainer 2>$null
    if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect the existing PostgreSQL container.' }
    $container=($inspection | ConvertFrom-Json)[0]
    $settings=@{}
    foreach ($entry in $container.Config.Env) {
        $pair=$entry -split '=',2
        $settings[$pair[0]]=$pair[1]
    }
    $binding=@($container.NetworkSettings.Ports.'5432/tcp' | Where-Object { $_.HostIp -eq '127.0.0.1' })
    if (!$container.State.Running -or $binding.Count -ne 1 -or !$settings.POSTGRES_PASSWORD -or !$settings.POSTGRES_USER -or !$settings.POSTGRES_DB) {
        throw 'Existing container requires a running loopback port and PostgreSQL credentials; supply an authorized URL explicitly.'
    }
    $dbUser=[Uri]::EscapeDataString($settings.POSTGRES_USER)
    $dbPassword=[Uri]::EscapeDataString($settings.POSTGRES_PASSWORD)
    $dbName=[Uri]::EscapeDataString($settings.POSTGRES_DB)
    $env:SEALGUARD_DATABASE_URL="postgresql+psycopg://${dbUser}:${dbPassword}@127.0.0.1:$($binding[0].HostPort)/${dbName}"
}
try {
    $ready=Invoke-RestMethod "http://127.0.0.1:$ApiPort/ready" -TimeoutSec 5
    $page=Invoke-WebRequest "http://127.0.0.1:$Port/account/login" -UseBasicParsing -TimeoutSec 5
    if ($ready.ready -and $ready.mode -eq 'postgresql' -and $page.StatusCode -eq 200) {
        $env:SEALGUARD_DATABASE_URL=$previousDatabase
        Write-Output "Review preview already available: http://127.0.0.1:$Port/account/login (API http://127.0.0.1:$ApiPort/ready)."
        return
    }
} catch { # Unavailable endpoints are handled by the port checks/startup below.
}
foreach ($candidate in @($Port,$ApiPort)) {
    if (Get-NetTCPConnection -State Listen -LocalPort $candidate -ErrorAction SilentlyContinue) {
        $env:SEALGUARD_DATABASE_URL=$previousDatabase
        throw "Port $candidate is already in use; select another preview port."
    }
}
$folder=Join-Path $ProjectRoot 'data/phase7-review'
New-Item -ItemType Directory -Force -Path $folder | Out-Null
$previousMode=$env:SEALGUARD_APPLICATION_MODE
$previousApi=$env:SEALGUARD_API_URL
$previousTemp=$env:TEMP
$previousTmp=$env:TMP
$previousWorker=$env:SEALGUARD_EMBEDDED_JOB_WORKER
try {
    $env:SEALGUARD_APPLICATION_MODE='postgresql'
    $env:SEALGUARD_API_URL="http://127.0.0.1:$ApiPort"
    $env:TEMP=$folder
    $env:TMP=$folder
    $env:SEALGUARD_EMBEDDED_JOB_WORKER='false'
    $api=Start-Process -FilePath $BackendPython -ArgumentList @('-m','uvicorn','app.main:app','--host','127.0.0.1','--port',"$ApiPort") -WorkingDirectory $BackendRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $folder 'api.log') -RedirectStandardError (Join-Path $folder 'api-error.log')
    $web=Start-Process -FilePath (Get-Command node).Source -ArgumentList @('node_modules/next/dist/bin/next','start','--hostname','127.0.0.1','--port',"$Port") -WorkingDirectory $FrontendRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $folder 'web.log') -RedirectStandardError (Join-Path $folder 'web-error.log')
    @{api_pid=$api.Id;web_pid=$web.Id;url="http://127.0.0.1:$Port";created_at=[DateTimeOffset]::UtcNow.ToString('o')} | ConvertTo-Json | Set-Content (Join-Path $folder 'processes.json')
    $available=$false
    for ($attempt=0; $attempt -lt 30; $attempt++) {
        try {
            $ready=Invoke-RestMethod "http://127.0.0.1:$ApiPort/ready" -TimeoutSec 2
            $page=Invoke-WebRequest "http://127.0.0.1:$Port/account/login" -UseBasicParsing -TimeoutSec 2
            if ($ready.ready -and $ready.mode -eq 'postgresql' -and $page.StatusCode -eq 200) { $available=$true; break }
        } catch { }
        Start-Sleep -Seconds 1
    }
    if (!$available) { throw 'Preview did not become ready. Inspect local data/phase7-review logs; do not share credentials.' }
    Write-Output "Review preview: http://127.0.0.1:$Port (API $ApiPort). Checklist: docs/PHASE_7_HUMAN_ACCESSIBILITY_CHECKLIST.md"
} finally {
    $env:SEALGUARD_APPLICATION_MODE=$previousMode
    $env:SEALGUARD_API_URL=$previousApi
    $env:TEMP=$previousTemp
    $env:TMP=$previousTmp
    $env:SEALGUARD_EMBEDDED_JOB_WORKER=$previousWorker
    $env:SEALGUARD_DATABASE_URL=$previousDatabase
}
