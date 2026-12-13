. "$PSScriptRoot/common.ps1"
Assert-BackendSetup

Push-Location -LiteralPath $ProjectRoot
try {
    Invoke-Checked $BackendPython @('-m', 'ml.experiments.finalize', 'evaluate')
    Invoke-Checked $BackendPython @('-m', 'ml.evaluation.plots')
} finally {
    Pop-Location
}
