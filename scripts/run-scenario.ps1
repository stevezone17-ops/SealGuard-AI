param([switch] $Paced)

. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $BackendRoot
try {
    $arguments = @('-m','app.services.iot_experiment')
    if ($Paced) { $arguments += '--paced' }
    Invoke-Checked $BackendPython $arguments
}
finally { Pop-Location }
