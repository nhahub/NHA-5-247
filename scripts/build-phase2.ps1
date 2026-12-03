$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$outFile = Join-Path $root 'workflows/AGY-01-client-intake-router.json'

function New-Node($id, $name, $type, [double]$version, [double]$x, [double]$y, $parameters) {
    @{ id=$id; name=$name; type=$type; typeVersion=$version; position=@($x,$y); parameters=$parameters }
}
function New-Schema($columns) {
    @($columns | ForEach-Object { @{ id=$_; displayName=$_; type='string'; canBeUsedToMatch=$false; display=$true; required=$false; defaultMatch=$false } })
}
function Add-Connection([hashtable]$Map,[string]$Source,[int]$OutputIndex,[string]$Target) {
    if (-not $Map.ContainsKey($Source)) { $Map[$Source]=@{main=@()} }
    $ports=$Map[$Source].main
    while ($ports.Count -le $OutputIndex) { $ports += ,@() }
    $links=@($ports[$OutputIndex]); $links += @{node=$Target;type='main';index=0}; $ports[$OutputIndex]=$links
    $Map[$Source].main=$ports
}

$validate = @'
const raw = $json.body && typeof $json.body === 'object' ? $json.body : $json;
const pick = (...keys) => { for (const k of keys) if (raw[k] !== undefined && raw[k] !== null) return raw[k]; return ''; };
const list = v => Array.isArray(v) ? v.map(x => String(x).trim()).filter(Boolean) : String(v ?? '').split(',').map(x => x.trim()).filter(Boolean);
const company=String(pick('company','Company name')).trim(), industry=String(pick('industry','Industry')).trim();
const contact_email=String(pick('contact_email','Contact email')).trim().toLowerCase(), tone=String(pick('tone','Tone')).trim().toLowerCase();
const audience=String(pick('audience','Target audience')).trim(), goal=String(pick('goal','Goal')).trim().toLowerCase();
const platforms=list(pick('platforms','Platforms')), language=String(pick('language','Language') || 'English').trim();
const brand_keywords=list(pick('brand_keywords','Brand keywords')).join(', '), banned_words=list(pick('banned_words','Banned words')).join(', ');
const telegram_chat_id=String(pick('telegram_chat_id','Telegram chat ID')).trim(), field_errors={};
if (!company) field_errors.company='Enter a company name.';
if (!industry) field_errors.industry='Enter an industry.';
if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(contact_email)) field_errors.contact_email='Enter a valid contact email.';
if (!['professional','friendly','bold','luxury','playful'].includes(tone)) field_errors.tone='Choose a listed tone.';
if (!audience) field_errors.audience='Enter a target audience.';
if (!['awareness','leads','sales','engagement'].includes(goal)) field_errors.goal='Choose a listed goal.';
if (!platforms.length) field_errors.platforms='Select at least one platform.';
if (Object.keys(field_errors).length) return [{json:{valid:false,ok:false,error:'Please correct the brief fields.',field_errors}}];
let hash=2166136261; for (const ch of contact_email) { hash ^= ch.charCodeAt(0); hash=Math.imul(hash,16777619); }
const now=new Date().toISOString(), client_id=`CL-${(hash>>>0).toString(36).toUpperCase().padStart(7,'0')}`;
const task_id=`TK-${now.slice(0,10).replaceAll('-','')}-${String(Date.now()).slice(-6)}`;
return [{json:{valid:true,ok:true,client_id,task_id,company,industry,contact_email,tone,audience,goal,platforms:platforms.join(', '),language,brand_keywords,banned_words,telegram_chat_id,status:'active',created_at:now,type:'content',task_status:'queued',current_step:'intake',error:'',started_at:now,finished_at:''}}];
'@
$buildTask = @'
const brief=$('Validate Brief').first().json;
return [{json:{task_id:brief.task_id,client_id:brief.client_id,type:'content',status:'queued',current_step:'intake',error:'',started_at:brief.started_at,finished_at:null}}];
'@
$response = @'
const brief=$('Validate Brief').first().json;
return [{json:{ok:true,task_id:brief.task_id,client_id:brief.client_id,status:'queued',message:`Thanks! Your task ID is ${brief.task_id}. Intake is saved; content and QA calls are stubs in Phase 2.`}}];
'@
$clientColumns = New-Schema @('client_id','company','industry','tone','audience','goal','platforms','contact_email','telegram_chat_id','brand_keywords','banned_words','status','created_at')
$taskColumns = New-Schema @('task_id','client_id','type','status','current_step','error','started_at','finished_at')
$clientValues = @{}
foreach ($column in @('client_id','company','industry','tone','audience','goal','platforms','contact_email','telegram_chat_id','brand_keywords','banned_words','created_at')) {
    $clientValues[$column] = '={{ $(''Validate Brief'').first().json.' + $column + ' }}'
}
$clientValues.status = 'active'
$taskValues = @{}
foreach ($column in @('task_id','client_id','type','status','current_step','error','started_at','finished_at')) { $taskValues[$column]="={{ `$json.$column }}" }

$formFields = @(
    @{fieldLabel='company';fieldType='text';requiredField=$true}, @{fieldLabel='industry';fieldType='text';requiredField=$true},
    @{fieldLabel='contact_email';fieldType='email';requiredField=$true},
    @{fieldLabel='tone';fieldType='dropdown';requiredField=$true;fieldOptions=@{values=@(@{option='professional'},@{option='friendly'},@{option='bold'},@{option='luxury'},@{option='playful'})}},
    @{fieldLabel='audience';fieldType='text';requiredField=$true},
    @{fieldLabel='goal';fieldType='dropdown';requiredField=$true;fieldOptions=@{values=@(@{option='awareness'},@{option='leads'},@{option='sales'},@{option='engagement'})}},
    @{fieldLabel='platforms';fieldType='checkbox';requiredField=$true;fieldOptions=@{values=@(@{option='telegram'},@{option='linkedin'},@{option='facebook'},@{option='instagram'},@{option='x'})}},
    @{fieldLabel='language';fieldType='dropdown';requiredField=$true;fieldOptions=@{values=@(@{option='English'},@{option='Arabic'})}},
    @{fieldLabel='brand_keywords';fieldType='text'}, @{fieldLabel='banned_words';fieldType='text'}, @{fieldLabel='telegram_chat_id';fieldType='text'}
)
$ifParams = @{options=@{};conditions=@{combinator='and';options=@{typeValidation='strict';leftValue='';version=2;caseSensitive=$true};conditions=@(@{leftValue='={{ $json.valid }}';rightValue=$true;id='valid-brief';operator=@{type='boolean';operation='equals'}})}}
$workflow = @{
    name='AGY-01 Client Intake & Router'
    nodes=@(
        (New-Node 'agy01-form' 'Client Brief' 'n8n-nodes-base.formTrigger' 2.2 -480 -120 @{formTitle='Client Brief';formDescription='Tell us about your company and marketing goals.';formFields=@{values=$formFields};responseMode='lastNode';options=@{path='client-brief';buttonLabel='Submit brief';appendAttribution=$false}}),
        (New-Node 'agy01-test-webhook' 'Intake Test Webhook' 'n8n-nodes-base.webhook' 2.1 -480 160 @{path='agy-client-intake-test';httpMethod='POST';options=@{};responseMode='lastNode'}),
        (New-Node 'agy01-validate' 'Validate Brief' 'n8n-nodes-base.code' 2 0 0 @{jsCode=$validate;mode='runOnceForAllItems'}),
        (New-Node 'agy01-if' 'Brief Valid?' 'n8n-nodes-base.if' 2.2 240 0 $ifParams),
        (New-Node 'agy01-upsert-client' 'Upsert Client' 'n8n-nodes-base.dataTable' 1.1 480 -120 @{options=@{};resource='row';operation='upsert';matchType='allConditions';dataTableId=@{__rl=$true;mode='name';value='clients'};filters=@{conditions=@(@{keyName='contact_email';condition='eq';keyValue='={{ $(''Validate Brief'').first().json.contact_email }}'})};columns=@{mappingMode='defineBelow';value=$clientValues;schema=$clientColumns}}),
        (New-Node 'agy01-task-payload' 'Build Task Payload' 'n8n-nodes-base.code' 2 720 -120 @{jsCode=$buildTask;mode='runOnceForAllItems'}),
        (New-Node 'agy01-insert-task' 'Create Intake Task' 'n8n-nodes-base.dataTable' 1.1 960 -120 @{options=@{};resource='row';operation='insert';dataTableId=@{__rl=$true;mode='name';value='tasks'};columns=@{mappingMode='defineBelow';value=$taskValues;schema=$taskColumns}}),
        (New-Node 'agy01-response' 'Intake Response' 'n8n-nodes-base.code' 2 1200 -120 @{jsCode=$response;mode='runOnceForAllItems'}),
        (New-Node 'agy01-invalid' 'Friendly Validation Error' 'n8n-nodes-base.code' 2 480 160 @{jsCode='return [{json:{ok:false,error:String($json.error || "Please correct the brief fields."),field_errors:$json.field_errors || {}}}];';mode='runOnceForAllItems'}),
        (New-Node 'agy01-note' 'Workflow Notes' 'n8n-nodes-base.stickyNote' 1 0 -520 @{content="## AGY-01 Client Intake & Router`nOwner: Member 1`nInputs: brief form or test webhook`nOutputs: client upsert, queued task, intake confirmation`nPhase 2 scope: content and QA calls are stubs.";height=170;width=420;color=7})
    )
    connections=@{}
    settings=@{saveManualExecutions=$true;executionOrder='v1';timezone='Africa/Cairo';errorWorkflow='0alyxkcoCxrvOyQ3'}
}
$connectionMap=@{}
Add-Connection $connectionMap 'Client Brief' 0 'Validate Brief'
Add-Connection $connectionMap 'Intake Test Webhook' 0 'Validate Brief'
Add-Connection $connectionMap 'Validate Brief' 0 'Brief Valid?'
Add-Connection $connectionMap 'Brief Valid?' 0 'Upsert Client'
Add-Connection $connectionMap 'Brief Valid?' 1 'Friendly Validation Error'
Add-Connection $connectionMap 'Upsert Client' 0 'Build Task Payload'
Add-Connection $connectionMap 'Build Task Payload' 0 'Create Intake Task'
Add-Connection $connectionMap 'Create Intake Task' 0 'Intake Response'
$workflow.connections=$connectionMap
$workflow | ConvertTo-Json -Depth 100 | Set-Content -LiteralPath $outFile -Encoding utf8
"WROTE|$outFile"
