. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $BackendRoot
try {
    Invoke-Checked $BackendPython @('-m','ruff','check','.')
    Invoke-Checked $BackendPython @('-m','ruff','format','--check','.')
    Invoke-Checked $BackendPython @('-m','pytest','-q')
} finally { Pop-Location }
