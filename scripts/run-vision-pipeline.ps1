param([ValidateSet('autoencoder','cnn','features','patchcore')][string] $Family = 'autoencoder')
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $ProjectRoot
try {
    & "$PSScriptRoot/validate-visual-dataset.ps1"
    & "$PSScriptRoot/train-vision-models.ps1" -Family $Family
} finally {
    Pop-Location
}
