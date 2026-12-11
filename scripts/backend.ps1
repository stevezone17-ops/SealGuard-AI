[CmdletBinding()]
param([ValidateRange(1, 65535)][int] $Port = 8000)

. "$PSScriptRoot/common.ps1"
Assert-BackendSetup

Push-Location -LiteralPath $BackendRoot
try {
    Write-Host "Starting FastAPI at http://127.0.0.1:$Port"
    Invoke-Checked $BackendPython @('-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', "$Port")
} finally {
    Pop-Location
}
