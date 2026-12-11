param([string[]] $Dataset)

. "$PSScriptRoot/common.ps1"
Assert-BackendSetup

Push-Location -LiteralPath $ProjectRoot
try {
    Invoke-Checked $BackendPython (@('-m', 'ml.pipeline', 'validate') + $Dataset)
} finally {
    Pop-Location
}
