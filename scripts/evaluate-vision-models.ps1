param([Parameter(Mandatory)][string] $Identifier)
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $ProjectRoot
try {
    Invoke-Checked $BackendPython @('-m', 'ml.vision.evaluate', $Identifier)
} finally {
    Pop-Location
}
