param([int] $Port=3190, [int] $ApiPort=8190)
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Assert-FrontendSetup
if (!$env:SEALGUARD_DATABASE_URL) { throw 'Set the authorized SEALGUARD_DATABASE_URL in process environment first.' }
foreach ($candidate in @($Port,$ApiPort)) {
    if (Get-NetTCPConnection -State Listen -LocalPort $candidate -ErrorAction SilentlyContinue) {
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
    Write-Output "Review preview: http://127.0.0.1:$Port (API $ApiPort). Checklist: docs/PHASE_7_HUMAN_ACCESSIBILITY_CHECKLIST.md"
} finally {
    $env:SEALGUARD_APPLICATION_MODE=$previousMode
    $env:SEALGUARD_API_URL=$previousApi
    $env:TEMP=$previousTemp
    $env:TMP=$previousTmp
    $env:SEALGUARD_EMBEDDED_JOB_WORKER=$previousWorker
}
