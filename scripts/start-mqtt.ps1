. "$PSScriptRoot/common.ps1"
if (!$env:SEALGUARD_MQTT_USERNAME -or !$env:SEALGUARD_MQTT_PASSWORD) {
    throw 'Set SEALGUARD_MQTT_USERNAME and SEALGUARD_MQTT_PASSWORD.'
}
Invoke-Checked 'docker' @('compose','-f',(Join-Path $ProjectRoot 'simulation/compose.yml'),'up','-d')
