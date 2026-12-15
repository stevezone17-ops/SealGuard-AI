param([string] $Channel = 'TS1', [int] $Cycle = 1)
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $BackendRoot
try {
    Invoke-Checked $BackendPython @('-m','app.services.replay',(Join-Path $ProjectRoot 'data/raw/hydraulic'),$Channel,$Cycle)
} finally { Pop-Location }
