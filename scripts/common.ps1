$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$BackendRoot = Join-Path $ProjectRoot 'backend'
$FrontendRoot = Join-Path $ProjectRoot 'frontend'
$BackendPython = Join-Path $BackendRoot '.venv/Scripts/python.exe'

function Invoke-Checked {
    param([string] $Executable, [string[]] $Arguments)
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Executable failed with exit code $LASTEXITCODE."
    }
}

function Assert-BackendSetup {
    if (!(Test-Path -LiteralPath $BackendPython -PathType Leaf)) {
        throw 'Backend dependencies are missing. Run scripts/setup.ps1 first.'
    }
}

function Assert-FrontendSetup {
    if (!(Test-Path -LiteralPath (Join-Path $FrontendRoot 'node_modules/next/dist/bin/next'))) {
        throw 'Frontend dependencies are missing. Run scripts/setup.ps1 first.'
    }
}
