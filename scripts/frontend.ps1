[CmdletBinding()]
param(
    [ValidateRange(1, 65535)][int] $Port = 3000,
    [string] $ApiUrl
)

. "$PSScriptRoot/common.ps1"
Assert-FrontendSetup

$previousApiUrl = $env:SEALGUARD_API_URL
if ($ApiUrl) { $env:SEALGUARD_API_URL = $ApiUrl }
Push-Location -LiteralPath $FrontendRoot
try {
    Write-Host "Starting Next.js at http://127.0.0.1:$Port"
    Invoke-Checked 'npm.cmd' @('run', 'dev', '--', '--port', "$Port")
} finally {
    Pop-Location
    $env:SEALGUARD_API_URL = $previousApiUrl
}
