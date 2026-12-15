. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $BackendRoot
try { Invoke-Checked $BackendPython @('-m','app.services.iot_experiment') }
finally { Pop-Location }
