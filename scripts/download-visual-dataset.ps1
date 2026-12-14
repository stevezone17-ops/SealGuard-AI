param([Parameter(Mandatory)][string] $Archive, [string] $Sha256)
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Push-Location -LiteralPath $ProjectRoot
try {
    $arguments = @('-m', 'ml.vision.acquire', (Resolve-Path -LiteralPath $Archive).Path)
    if ($Sha256) { $arguments += @('--sha256', $Sha256) }
    Invoke-Checked $BackendPython $arguments
} finally {
    Pop-Location
}
