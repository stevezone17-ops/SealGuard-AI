param([switch] $Mqtt)
$previous = $env:SEALGUARD_MQTT_ENABLED
try {
    if ($Mqtt) { $env:SEALGUARD_MQTT_ENABLED = 'true' }
    & "$PSScriptRoot/dev.ps1"
} finally {
    $env:SEALGUARD_MQTT_ENABLED = $previous
}
