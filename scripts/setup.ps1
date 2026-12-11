[CmdletBinding()]
param([string] $Python = 'python.exe')

. "$PSScriptRoot/common.ps1"

if (!(Get-Command $Python -ErrorAction SilentlyContinue)) {
    throw 'Python 3.12 is required. Install it or pass its full executable path with -Python.'
}
if (!(Get-Command node.exe -ErrorAction SilentlyContinue) -or !(Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
    throw 'Install Node.js 22 LTS with npm before setup.'
}

$pythonVersion = & $Python --version
if ($LASTEXITCODE -ne 0 -or $pythonVersion -notmatch '^Python 3\.12\.') {
    throw "Use Python 3.12. Found $pythonVersion."
}
$nodeVersion = [version] ((& node.exe --version).TrimStart('v'))
if ($nodeVersion.Major -ne 22) { throw "Use Node.js 22 LTS. Found $nodeVersion." }

if (!(Test-Path -LiteralPath $BackendPython -PathType Leaf)) {
    Invoke-Checked $Python @('-m', 'venv', (Join-Path $BackendRoot '.venv'))
}
$venvVersion = & $BackendPython --version
if ($LASTEXITCODE -ne 0 -or $venvVersion -notmatch '^Python 3\.12\.') {
    throw "Recreate the backend virtual environment with Python 3.12. Found $venvVersion."
}
Invoke-Checked $BackendPython @('-m', 'pip', 'install', '-r', (Join-Path $BackendRoot 'requirements.txt'))

Push-Location -LiteralPath $FrontendRoot
try {
    Invoke-Checked 'npm.cmd' @('ci')
} finally {
    Pop-Location
}

Write-Host 'Setup complete. Run scripts/dev.ps1 from the repository root.'
