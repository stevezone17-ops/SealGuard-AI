. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $BackendRoot
try { Invoke-Checked $BackendPython @('-m','uvicorn','app.main:app','--host','127.0.0.1') }
finally { Pop-Location }
