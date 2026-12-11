[CmdletBinding()]
param([string] $BrowserChannel)

. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
Assert-FrontendSetup

Push-Location -LiteralPath $BackendRoot
try {
    Invoke-Checked $BackendPython @('-m', 'ruff', 'check', '.')
    Invoke-Checked $BackendPython @('-m', 'ruff', 'format', '--check', '.')
    Invoke-Checked $BackendPython @('-m', 'pytest', '-q')
} finally {
    Pop-Location
}

$previousPython = $env:SEALGUARD_TEST_PYTHON
$previousChannel = $env:PLAYWRIGHT_CHANNEL
Push-Location -LiteralPath $FrontendRoot
try {
    Invoke-Checked 'npm.cmd' @('run', 'lint')
    Invoke-Checked 'npm.cmd' @('run', 'typecheck')
    Invoke-Checked 'npm.cmd' @('test')
    Invoke-Checked 'npm.cmd' @('run', 'build')

    $env:SEALGUARD_TEST_PYTHON = $BackendPython
    if ($BrowserChannel) { $env:PLAYWRIGHT_CHANNEL = $BrowserChannel }
    if (!$env:PLAYWRIGHT_CHANNEL) {
        Invoke-Checked 'npx.cmd' @('playwright', 'install', 'chromium')
    }
    Invoke-Checked 'npm.cmd' @('run', 'test:e2e')
} finally {
    Pop-Location
    $env:SEALGUARD_TEST_PYTHON = $previousPython
    $env:PLAYWRIGHT_CHANNEL = $previousChannel
}
