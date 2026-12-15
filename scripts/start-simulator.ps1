param([string] $Scenario = 'normal', [int] $Assets = 1, [double] $Severity = 0.7)
$payload = @{action='start'; config=@{scenario=$Scenario; assets=$Assets; severity=$Severity}}
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/v1/iot/simulation' -Method Post -ContentType 'application/json' -Body ($payload | ConvertTo-Json -Depth 3)
