
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $ProjectRoot
try {
    Invoke-Checked $BackendPython @('-m', 'ml.vision.quality')
} finally {
    Pop-Location
}
