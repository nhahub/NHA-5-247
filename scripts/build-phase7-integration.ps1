$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent;$file=Join-Path $root 'workflows/AGY-01-client-intake-router.json'
$wf=Get-Content -Raw -LiteralPath $file|ConvertFrom-Json
$wf.nodes=@($wf.nodes|Where-Object{$_.name -notin @('Intake Response')})
$wf.nodes|Where-Object{$_.name -eq 'Workflow Notes'}|ForEach-Object{$_.parameters.content="## AGY-01 Client Intake & Router`nOwner: Member 1`nInputs: brief form or test webhook`nOutputs: client upsert, queued task, AGY-02 drafts, AGY-05 QA, fire-and-forget AGY-03 approvals.`nThe parent returns without waiting for human approvals."}
$writerCode=@'
const b=$('Validate Brief').first().json;const list=v=>String(v||'').split(',').map(x=>x.trim()).filter(Boolean);return [{json:{task_id:b.task_id,client_id:b.client_id,brief:{company:b.company,industry:b.industry,tone:b.tone,audience:b.audience,goal:b.goal,platforms:list(b.platforms),language:b.language,brand_keywords:list(b.brand_keywords),banned_words:list(b.banned_words)},meta:{attempt:1,source_workflow:'AGY-01'},payload:{}}}];
'@
$qaCode=@'
const b=$('Validate Brief').first().json;const platforms=String(b.platforms||'').split(',').map(x=>x.trim()).filter(Boolean);return [{json:{task_id:b.task_id,client_id:b.client_id,brief:{company:b.company,industry:b.industry,tone:b.tone,audience:b.audience,goal:b.goal,platforms,language:b.language,brand_keywords:String(b.brand_keywords||'').split(',').map(x=>x.trim()).filter(Boolean),banned_words:String(b.banned_words||'').split(',').map(x=>x.trim()).filter(Boolean)},banned_words:String(b.banned_words||'').split(',').map(x=>x.trim()).filter(Boolean),meta:{attempt:1}}}];
'@
$approvalCode=@'
const r=$json;const b=$('Validate Brief').first().json;const items=Array.isArray(r.items)?r.items:[];return items.filter(x=>x.status==='QA_Passed'&&x.content_id).map(x=>({json:{content_id:x.content_id,task_id:b.task_id,client_id:b.client_id}}));
'@
$responseCode=@'
const b=$('Validate Brief').first().json;return [{json:{ok:true,task_id:b.task_id,client_id:b.client_id,status:'queued',message:`Brief received. Content is being written and QA checked; approvals run in the background. Task: ${b.task_id}`}}];
'@
function AddNode($id,$name,$type,[double]$v,[double]$x,[double]$y,$params){$script:Nodes+=@(@{id=$id;name=$name;type=$type;typeVersion=$v;position=@($x,$y);parameters=$params})}
function New-Conn($to){$inner=[System.Collections.ArrayList]::new();[void]$inner.Add(@{node=$to;type='main';index=0});$outer=[System.Collections.ArrayList]::new();[void]$outer.Add($inner);return @{main=$outer}}
$script:Nodes=@($wf.nodes)
AddNode 'agy01-envelope' 'Build Content Envelope' 'n8n-nodes-base.code' 2 1200 -120 @{mode='runOnceForAllItems';jsCode=$writerCode}
AddNode 'agy01-writer' 'Call AGY-02 Content Writer' 'n8n-nodes-base.executeWorkflow' 1.2 1440 -120 @{source='database';workflowId=@{__rl=$true;mode='id';value='jLKJdLV03cVr0FRO'};mode='once';options=@{waitForSubWorkflow=$true}}
AddNode 'agy01-qa-input' 'Build QA Input' 'n8n-nodes-base.code' 2 1680 -120 @{mode='runOnceForAllItems';jsCode=$qaCode}
AddNode 'agy01-qa' 'Call AGY-05 QA Check' 'n8n-nodes-base.executeWorkflow' 1.2 1920 -120 @{source='database';workflowId=@{__rl=$true;mode='id';value='cmrT3lBqAqZ9BSIN'};mode='once';options=@{waitForSubWorkflow=$true}}
AddNode 'agy01-approved' 'Select QA Passed Items' 'n8n-nodes-base.code' 2 2160 -120 @{mode='runOnceForAllItems';jsCode=$approvalCode}
AddNode 'agy01-approval' 'Start AGY-03 Approvals (No Wait)' 'n8n-nodes-base.executeWorkflow' 1.2 2400 -120 @{source='database';workflowId=@{__rl=$true;mode='id';value='KhZJfDS6TTQLje3k'};mode='each';options=@{waitForSubWorkflow=$false}}
AddNode 'agy01-response' 'Intake Response' 'n8n-nodes-base.code' 2 2640 -120 @{mode='runOnceForAllItems';jsCode=$responseCode}
$wf.nodes=$script:Nodes
$wf.connections.'Create Intake Task'.main=(New-Conn 'Build Content Envelope').main
$wf.connections | Add-Member -NotePropertyName 'Build Content Envelope' -NotePropertyValue (New-Conn 'Call AGY-02 Content Writer') -Force
$wf.connections | Add-Member -NotePropertyName 'Call AGY-02 Content Writer' -NotePropertyValue (New-Conn 'Build QA Input') -Force
$wf.connections | Add-Member -NotePropertyName 'Build QA Input' -NotePropertyValue (New-Conn 'Call AGY-05 QA Check') -Force
$wf.connections | Add-Member -NotePropertyName 'Call AGY-05 QA Check' -NotePropertyValue (New-Conn 'Select QA Passed Items') -Force
$wf.connections | Add-Member -NotePropertyName 'Select QA Passed Items' -NotePropertyValue (New-Conn 'Start AGY-03 Approvals (No Wait)') -Force
$wf.connections | Add-Member -NotePropertyName 'Start AGY-03 Approvals (No Wait)' -NotePropertyValue (New-Conn 'Intake Response') -Force
$wf|ConvertTo-Json -Depth 100|Set-Content -LiteralPath $file -Encoding utf8
"UPDATED|$file"

