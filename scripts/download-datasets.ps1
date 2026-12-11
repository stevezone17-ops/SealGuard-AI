param([string[]] $Dataset)

. "$PSScriptRoot/common.ps1"
Assert-BackendSetup

Push-Location -LiteralPath $ProjectRoot
try {
    Invoke-Checked $BackendPython (@('-m', 'ml.pipeline', 'download') + $Dataset)
} finally {
    Pop-Location
}
