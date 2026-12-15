. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $BackendRoot
try { Invoke-Checked $BackendPython @('-m','app.services.seed_database') }
finally { Pop-Location }
