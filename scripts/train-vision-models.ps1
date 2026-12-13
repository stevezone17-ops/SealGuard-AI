param([ValidateSet('autoencoder','cnn','features','patchcore')][string] $Family = 'autoencoder', [int] $Resolution = 128, [int] $Epochs = 5)
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $ProjectRoot
try {
    Invoke-Checked $BackendPython @('-m', 'ml.vision.develop', $Family, '--resolution', $Resolution, '--epochs', $Epochs)
} finally {
    Pop-Location
}
