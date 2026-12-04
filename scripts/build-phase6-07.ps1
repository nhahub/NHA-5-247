$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$out=Join-Path $root 'workflows/AGY-07-client-status-page.json'
function N($id,$name,$type,[double]$version,[double]$x,[double]$y,$parameters){$node=@{id=$id;name=$name;type=$type;typeVersion=$version;position=@($x,$y);parameters=$parameters};if($parameters.ContainsKey('alwaysOutputData')){$node.alwaysOutputData=[bool]$parameters.alwaysOutputData;$parameters.Remove('alwaysOutputData')|Out-Null};return $node}
function C([hashtable]$map,[string]$from,[int]$outIndex,[string]$to){if(-not $map.ContainsKey($from)){$map[$from]=@{main=@()}};$p=$map[$from].main;while($p.Count -le $outIndex){$p+=,@()};$a=@($p[$outIndex]);$a+=@{node=$to;type='main';index=0};$p[$outIndex]=$a;$map[$from].main=$p}
$clientSchema=@(@{id='contact_email';displayName='contact_email';type='string';canBeUsedToMatch=$false;display=$true;required=$false;defaultMatch=$false})
$normalize=@'
const d=$json.body&&typeof $json.body==='object'?$json.body:$json;const direct=String(d.contact_email||d.email||d['field-0']||'').trim().toLowerCase();const text=String(d.chatInput||d.message||'');const email=direct||((text.match(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i)||[])[0]||'').toLowerCase();return [{json:{contact_email:email}}];
'@
$summary=@'
const c=$('Get Client for Status Page').first()?.json||{};const tasks=$('Get Latest Client Tasks').all().map(x=>x.json).filter(x=>x.task_id);const content=$input.all().map(x=>x.json).filter(x=>x.content_id);if(!c.client_id)return [{json:{output:'We could not find an account for that email. Please check the address or contact the agency.'}}];
const counts={};for(const x of content){const s=String(x.status||'unknown');counts[s]=(counts[s]||0)+1;}const latest=tasks.sort((a,b)=>String(b.started_at||'').localeCompare(String(a.started_at||''))).slice(0,5);const taskText=latest.length?latest.map(t=>`• ${t.task_id}: ${t.status||'unknown'}${t.current_step?` (${t.current_step})`:''}`).join('\n'):'No recent tasks.';const countText=Object.keys(counts).length?Object.keys(counts).sort().map(s=>`${s}: ${counts[s]}`).join('\n'):'No content items yet.';return [{json:{output:`Status for ${c.company||'your account'}\n\nLatest tasks\n${taskText}\n\nContent counts by status\n${countText}`}}];
'@
$nodes=@(
 (N 'agy07-form' 'Status Page Form' 'n8n-nodes-base.formTrigger' 2.2 -880 0 @{formTitle='Client Status Page';formDescription='Enter the contact email used for your client account.';formFields=@{values=@(@{fieldLabel='contact_email';fieldType='email';requiredField=$true})};responseMode='lastNode';options=@{path='agency-status-page';buttonLabel='Show status';appendAttribution=$false}}),
 (N 'agy07-normalize' 'Normalize Status Request' 'n8n-nodes-base.code' 2 -640 -120 @{mode='runOnceForAllItems';jsCode=$normalize}),
 (N 'agy07-client' 'Get Client for Status Page' 'n8n-nodes-base.dataTable' 1.1 -400 -120 @{resource='row';operation='get';dataTableId=@{__rl=$true;mode='name';value='clients'};matchType='allConditions';filters=@{conditions=@(@{keyName='contact_email';condition='eq';keyValue='={{ $(''Normalize Status Request'').first().json.contact_email }}'})};returnAll=$true;options=@{};alwaysOutputData=$true}),
 (N 'agy07-tasks' 'Get Latest Client Tasks' 'n8n-nodes-base.dataTable' 1.1 -160 -120 @{resource='row';operation='get';dataTableId=@{__rl=$true;mode='name';value='tasks'};matchType='allConditions';filters=@{conditions=@(@{keyName='client_id';condition='eq';keyValue='={{ $(''Get Client for Status Page'').first().json.client_id || ''__unknown__'' }}'})};returnAll=$true;options=@{};alwaysOutputData=$true}),
 (N 'agy07-content' 'Get Client Content' 'n8n-nodes-base.dataTable' 1.1 80 -120 @{resource='row';operation='get';dataTableId=@{__rl=$true;mode='name';value='content_calendar'};matchType='allConditions';filters=@{conditions=@(@{keyName='client_id';condition='eq';keyValue='={{ $(''Get Client for Status Page'').first().json.client_id || ''__unknown__'' }}'})};returnAll=$true;options=@{};alwaysOutputData=$true}),
 (N 'agy07-summary' 'Build Status Summary' 'n8n-nodes-base.code' 2 320 -120 @{mode='runOnceForAllItems';jsCode=$summary}),
 (N 'agy07-end' 'Show Status Completion' 'n8n-nodes-base.form' 1 560 -120 @{operation='completion';respondWith='showText';responseText='={{ $json.output }}';options=@{formTitle='Status Lookup Result';appendAttribution=$false}}),
 (N 'agy07-note' 'Workflow Notes' 'n8n-nodes-base.stickyNote' 1 -640 -440 @{content="## AGY-07 Client Status Page`nHosted Chat failed on this local instance; use the contact_email form at localhost:5679/form/agency-status-page. Unknown email returns a polite refusal. Only tasks and content counts are returned; no Telegram reading.";height=170;width=520;color=7})
)
$connections=@{};C $connections 'Status Page Form' 0 'Normalize Status Request';C $connections 'Normalize Status Request' 0 'Get Client for Status Page';C $connections 'Get Client for Status Page' 0 'Get Latest Client Tasks';C $connections 'Get Latest Client Tasks' 0 'Get Client Content';C $connections 'Get Client Content' 0 'Build Status Summary';C $connections 'Build Status Summary' 0 'Show Status Completion'
$wf=@{name='AGY-07 Client Status Page';nodes=$nodes;connections=$connections;settings=@{saveManualExecutions=$true;executionOrder='v1';timezone='Africa/Cairo';errorWorkflow='0alyxkcoCxrvOyQ3';saveDataSuccessExecution='none';saveDataErrorExecution='none'}}
$wf|ConvertTo-Json -Depth 100|Set-Content -LiteralPath $out -Encoding utf8
"WROTE|$out"


