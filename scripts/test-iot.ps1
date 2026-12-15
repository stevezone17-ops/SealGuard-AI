param([switch] $Mqtt)
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
$previous = $env:SEALGUARD_TEST_MQTT
Push-Location -LiteralPath $BackendRoot
try {
    if ($Mqtt) { $env:SEALGUARD_TEST_MQTT = '1' }
    Invoke-Checked $BackendPython @('-m','pytest','-q','tests')
} finally {
    Pop-Location
    $env:SEALGUARD_TEST_MQTT = $previous
}
