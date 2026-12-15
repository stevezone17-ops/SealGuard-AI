. "$PSScriptRoot/common.ps1"
Invoke-Checked 'docker' @('compose', '-f', (Join-Path $ProjectRoot 'simulation/compose.postgres.yml'), 'up', '-d', '--wait')
