[CmdletBinding()]
param([string]$KeyFile=(Join-Path (Split-Path $PSScriptRoot -Parent) '.n8n-key'))
$ErrorActionPreference='Stop'
$base='http://localhost:5678'
$key=$env:N8N_API_KEY
if([string]::IsNullOrWhiteSpace($key) -and (Test-Path -LiteralPath $KeyFile -PathType Leaf)){$key=(Get-Content -Raw -LiteralPath $KeyFile).Trim()}
if([string]::IsNullOrWhiteSpace($key)){throw 'n8n API key unavailable; value suppressed.'}
$headers=@{'X-N8N-API-KEY'=$key}
$results=New-Object System.Collections.Generic.List[object]
function Add-Check([string]$Name,[bool]$Pass,[string]$Detail){$script:results.Add([pscustomobject]@{Check=$Name;Result=$(if($Pass){'PASS'}else{'FAIL'});Detail=$Detail})|Out-Null}
try{
  $wf=Invoke-RestMethod -Method Get -Uri "$base/api/v1/workflows?limit=250" -Headers $headers -TimeoutSec 15
  $agency=@($wf.data|Where-Object {$_.name.StartsWith('AGY-',[StringComparison]::Ordinal)}|Sort-Object name)
  foreach($item in $agency){$is98=$item.name -like 'AGY-98*';Add-Check "Workflow $($item.name)" ([bool]$item.active -or $is98) ("id={0}; {1}" -f $item.id,$(if($item.active){'active'}else{'inactive'}))}
  Add-Check 'AGY workflow inventory' ($agency.Count -gt 0) ("{0} workflows" -f $agency.Count)
}catch{Add-Check 'AGY workflow inventory' $false 'API request failed; key details suppressed.'}
try{
  $creds=Invoke-RestMethod -Method Get -Uri "$base/api/v1/credentials?limit=250" -Headers $headers -TimeoutSec 15
  $names=@($creds.data|ForEach-Object {[string]$_.name})
  foreach($name in @('Telegram account','SMTP account')){Add-Check "Credential $name" ($names -ccontains $name) $(if($names -ccontains $name){'exists by name'}else{'not found by name'})}
}catch{Add-Check 'Credential inventory' $false 'API request failed; credential values are never read or displayed.'}
foreach($path in @('/','/form/client-brief','/form/agency-lead-form','/form/agency-status-page')){
  try{$null=Invoke-RestMethod -Method Get -Uri "$base$path" -TimeoutSec 12;Add-Check "GET $path" $true 'responded successfully'}
  catch{$code=$null;if($_.Exception.Response -and $_.Exception.Response.StatusCode){$code=[int]$_.Exception.Response.StatusCode};Add-Check "GET $path" $false $(if($code){"HTTP $code"}else{'request failed'})}
}
$resultArray=$results.ToArray()
$resultArray|Format-Table -AutoSize
$failed=@($resultArray|Where-Object {$_.Result -eq 'FAIL'}).Count
"TOTAL: $($resultArray.Count) checks; $failed failed."
$key=$null;$headers=$null;Remove-Variable key,headers -ErrorAction SilentlyContinue
if($failed -gt 0){exit 1}

