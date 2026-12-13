. "$PSScriptRoot/common.ps1"
Assert-BackendSetup

Push-Location -LiteralPath $ProjectRoot
try {
    Invoke-Checked $BackendPython @('-m', 'ml.experiments.baseline')
    foreach ($Dataset in @('ai4i', 'hydraulic')) {
        Invoke-Checked $BackendPython @('-m', 'ml.training.classifiers', $Dataset)
        Invoke-Checked $BackendPython @('-m', 'ml.training.anomaly', $Dataset)
        Invoke-Checked $BackendPython @('-m', 'ml.training.selection', $Dataset)
    }
    Invoke-Checked $BackendPython @('-m', 'ml.evaluation.robustness')
    Invoke-Checked $BackendPython @('-m', 'ml.evaluation.calibration')
    Invoke-Checked $BackendPython @('-m', 'ml.evaluation.explain')
    Invoke-Checked $BackendPython @('-m', 'ml.experiments.finalize', 'freeze')
} finally {
    Pop-Location
}
