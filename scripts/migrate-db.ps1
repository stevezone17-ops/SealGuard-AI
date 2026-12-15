. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $BackendRoot
try { Invoke-Checked $BackendPython @('-m','alembic','upgrade','head') }
finally { Pop-Location }
