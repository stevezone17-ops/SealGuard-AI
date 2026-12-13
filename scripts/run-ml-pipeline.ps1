$ErrorActionPreference = 'Stop'
& "$PSScriptRoot/train-models.ps1"
& "$PSScriptRoot/evaluate-models.ps1"
