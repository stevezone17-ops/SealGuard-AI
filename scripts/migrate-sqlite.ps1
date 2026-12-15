param([Parameter(Mandatory)][string] $Source, [Parameter(Mandatory)][guid] $Workspace)
. "$PSScriptRoot/common.ps1"
Assert-BackendSetup
$path = (Resolve-Path -LiteralPath $Source).Path
Push-Location -LiteralPath $BackendRoot
try { Invoke-Checked $BackendPython @('-m','app.services.import_sqlite',$path,$Workspace.ToString()) }
finally { Pop-Location }
