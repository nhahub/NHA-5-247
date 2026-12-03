
param(
  [switch]$Confirm,
  [string]$KeyFile=(Join-Path (Split-Path $PSScriptRoot -Parent) '.n8n-key')
)
$ErrorActionPreference='Stop'
$base='http://localhost:5678/api/v1'
$key=$env:N8N_API_KEY
if([string]::IsNullOrWhiteSpace($key) -and (Test-Path -LiteralPath $KeyFile -PathType Leaf)){$key=(Get-Content -Raw -LiteralPath $KeyFile).Trim()}
if([string]::IsNullOrWhiteSpace($key)){throw 'n8n API key unavailable; value suppressed.'}
$headers=@{'X-N8N-API-KEY'=$key}
$tables=[ordered]@{clients='W7zrlf4B33TBa7US';tasks='GEccSEZFANNVvjc9';content_calendar='bZdk10Hum6KSgx44';leads='LoTd7SO20zyY70yC';email_log='VyPYPaOUbyuiWu2U';reports='M51HmClcIZeyfIEV'}
$rowsByTable=@{}
$testLeadIds=@{}
$testTaskIds=@{}
$testClientIds=@{}
foreach($name in $tables.Keys){$response=Invoke-RestMethod -Method Get -Uri "$base/data-tables/$($tables[$name])/rows" -Headers $headers -TimeoutSec 20;$rowsByTable[$name]=@($response.data)}
foreach($r in $rowsByTable.leads){$fake=([string]$r.name -match '(?i)demo|test|fake|regression|tc[-_ ]?\d+') -or ([string]$r.email -ieq 'lead-test@example.com');if($fake){$testLeadIds[[string]$r.lead_id]=$true;if($r.client_id){$testClientIds[[string]$r.client_id]=$true}}}
foreach($r in $rowsByTable.tasks){if(([string]$r.task_id -match '(?i)demo|test|fake|regression|tc[-_ ]?\d+') -or ($r.client_id -and $testClientIds.ContainsKey([string]$r.client_id))){$testTaskIds[[string]$r.task_id]=$true}}
$candidates=New-Object System.Collections.Generic.List[object]
foreach($name in $tables.Keys){$rs=@($rowsByTable[$name]);"$name`: $($rs.Count) rows";foreach($r in $rs){$reason=$null;$id=[string]$r.id
  if($name -eq 'clients' -and (([string]$r.company -match '(?i)demo|test|fake|regression|tc[-_ ]?\d+') -or ([string]$r.contact_email -ieq 'lead-test@example.com'))){$reason='test company or safe test mailbox';$testClientIds[[string]$r.client_id]=$true}
  elseif($name -eq 'tasks' -and $testTaskIds.ContainsKey([string]$r.task_id)){$reason='test task marker or test client'}
  elseif($name -eq 'leads' -and $testLeadIds.ContainsKey([string]$r.lead_id)){$reason='fake lead marker or safe test mailbox'}
  elseif($name -eq 'content_calendar' -and ($testTaskIds.ContainsKey([string]$r.task_id) -or ([string]$r.client_id -and $testClientIds.ContainsKey([string]$r.client_id)))){$reason='linked test task or client'}
  elseif($name -eq 'email_log' -and ($testLeadIds.ContainsKey([string]$r.lead_id) -or ([string]$r.client_id -and $testClientIds.ContainsKey([string]$r.client_id)))){$reason='linked test lead or client'}
  elseif($name -eq 'reports' -and [string]$r.client_id -and $testClientIds.ContainsKey([string]$r.client_id)){$reason='linked test client'}
  if($reason){$candidates.Add([pscustomobject]@{Table=$name;Id=$id;Reason=$reason;Row=$r})|Out-Null}
  if($name -eq 'content_calendar' -and $r.status -eq 'Pending_Approval'){"PENDING_APPROVAL_REVIEW: row=$id; task=$($r.task_id)"}
}}
'Potential test rows (IDs only):'
$candidates|Select-Object Table,Id,Reason|Format-Table -AutoSize
if(-not $Confirm){'DRY RUN ONLY: no rows were deleted. Rerun with -Confirm and type DELETE to remove only marked test rows.'}
else{
  $answer=Read-Host 'Type DELETE to permanently remove only the listed test rows; all other rows remain'
  if($answer -cne 'DELETE'){'Confirmation not received; nothing was deleted.'}
  else{foreach($candidate in $candidates){$filter=@{type='and';filters=@(@{columnName='id';condition='eq';value=[int]$candidate.Id})};$null=Invoke-RestMethod -Method Delete -Uri "$base/data-tables/$($tables[$candidate.Table])/rows/delete" -Headers $headers -ContentType 'application/json' -Body (@{filter=$filter}|ConvertTo-Json -Depth 20 -Compress);"DELETED: $($candidate.Table) row $($candidate.Id)"}}
}
$key=$null;$headers=$null;Remove-Variable key,headers -ErrorAction SilentlyContinue

