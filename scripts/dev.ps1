[CmdletBinding()]
param(
    [ValidateRange(1, 65535)][int] $BackendPort = 8000,
    [ValidateRange(1, 65535)][int] $FrontendPort = 3000
)

. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Assert-FrontendSetup
if ($BackendPort -eq $FrontendPort) { throw 'Choose different ports for the API and frontend.' }

foreach ($port in @($BackendPort, $FrontendPort)) {
    $probe = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, $port)
    try { $probe.Start() } catch { throw "Loopback port $port is unavailable. Choose another port." } finally { $probe.Stop() }
}

$logs = Join-Path $ProjectRoot 'artifacts/dev'
[IO.Directory]::CreateDirectory($logs) | Out-Null
$previousApiUrl = $env:SEALGUARD_API_URL
$api = $null
$web = $null
$apiUrl = "http://127.0.0.1:$BackendPort"
$webUrl = "http://127.0.0.1:$FrontendPort"

function Wait-Service {
    param([Diagnostics.Process] $Process, [string] $Name, [string] $Url)
    $deadline = [DateTime]::UtcNow.AddSeconds(60)
    while ([DateTime]::UtcNow -lt $deadline) {
        if ($Process.HasExited) { throw "$Name exited with code $($Process.ExitCode). See $logs." }
        $response = $null
        try { $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3 } catch {}
        if ($response -and $response.StatusCode -eq 200) { return }
        Start-Sleep -Milliseconds 400
    }
    throw "$Name did not become ready at $Url. See $logs."
}

try {
    $env:SEALGUARD_API_URL = $apiUrl
    $api = Start-Process -FilePath $BackendPython -WorkingDirectory $BackendRoot -ArgumentList '-m','uvicorn','app.main:app','--host','127.0.0.1','--port',"$BackendPort" -RedirectStandardOutput (Join-Path $logs 'backend.log') -RedirectStandardError (Join-Path $logs 'backend-error.log') -WindowStyle Hidden -PassThru
    Wait-Service $api 'FastAPI' "$apiUrl/health"
    $web = Start-Process -FilePath (Get-Command node.exe).Source -WorkingDirectory $FrontendRoot -ArgumentList 'node_modules/next/dist/bin/next','dev','--hostname','127.0.0.1','--port',"$FrontendPort" -RedirectStandardOutput (Join-Path $logs 'frontend.log') -RedirectStandardError (Join-Path $logs 'frontend-error.log') -WindowStyle Hidden -PassThru
    Wait-Service $web 'Next.js' $webUrl

    Write-Host "Frontend $webUrl | API $apiUrl | Logs $logs"
    Write-Host 'Press Ctrl+C to stop both services.'
    while (!$api.HasExited -and !$web.HasExited) { Start-Sleep -Milliseconds 500 }
    $stopped = if ($api.HasExited) { 'FastAPI' } else { 'Next.js' }
    $exitCode = if ($api.HasExited) { $api.ExitCode } else { $web.ExitCode }
    throw "$stopped exited with code $exitCode. See $logs."
} finally {
    foreach ($service in @($web, $api)) {
        if ($service -and !$service.HasExited) {
            & taskkill.exe /PID $service.Id /T /F | Out-Null
        }
    }
    $env:SEALGUARD_API_URL = $previousApiUrl
}
