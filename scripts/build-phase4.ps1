$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$outFile = Join-Path $root 'workflows/AGY-03-approval-publishing.json'

function N($id,$name,$type,[double]$version,[double]$x,[double]$y,$parameters,$credentials=$null) {
    $node = @{ id=$id; name=$name; type=$type; typeVersion=$version; position=@($x,$y); parameters=$parameters }
    if ($credentials) { $node.credentials=$credentials }
    return $node
}
function C([hashtable]$map,[string]$from,[int]$out,[string]$to) {
    if (-not $map.ContainsKey($from)) { $map[$from]=@{main=@()} }
    $ports=$map[$from].main
    while ($ports.Count -le $out) { $ports += ,@() }
    $links=@($ports[$out]); $links += @{node=$to;type='main';index=0}; $ports[$out]=$links; $map[$from].main=$ports
}

$tg = @{ telegramApi=@{name='Telegram account';id='p0c2vBSFK8rzfKD4'} }
$calendarSchema = @(
    @{id='status';displayName='status';type='string';canBeUsedToMatch=$false;display=$true;required=$false;defaultMatch=$false},
    @{id='image_url';displayName='image_url';type='string';canBeUsedToMatch=$false;display=$true;required=$false;defaultMatch=$false},
    @{id='qa_notes';displayName='qa_notes';type='string';canBeUsedToMatch=$false;display=$true;required=$false;defaultMatch=$false},
    @{id='published_at';displayName='published_at';type='date';canBeUsedToMatch=$false;display=$true;required=$false;defaultMatch=$false},
    @{id='post_url';displayName='post_url';type='string';canBeUsedToMatch=$false;display=$true;required=$false;defaultMatch=$false}
)
$formatApproval = @'
const IMAGE_MODE = 'none';
if (!['none','local_card'].includes(IMAGE_MODE)) throw new Error('IMAGE_MODE must be none or local_card.');
if (IMAGE_MODE !== 'none') throw new Error('Only IMAGE_MODE=none is enabled for this deployment.');
const row = $('Select QA_Passed Row').first()?.json || {};
if (!row.content_id) return [{json:{ok:false,error:'No QA_Passed content row was found.'}}];
const rawUrl = String($execution.resumeFormUrl || '');
if (!rawUrl) throw new Error('Wait form URL is unavailable before approval message.');
const approvalUrl = rawUrl.replace('localhost:5678','localhost:5679').replace(':5678',':5679');
const esc = v => String(v ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const htmlUrl = approvalUrl.replace(/&/g,'&amp;').replace(/"/g,'&quot;');
const html = `<b>Content approval needed</b>\nContent ID: <code>${esc(row.content_id)}</code>\n\n${esc(row.title || '')}\n${esc(row.body || '')}\n\n<a href="${htmlUrl}">Open approval form</a>\nIf the link is not clickable, copy this line:\n${esc(approvalUrl)}`;
const plain = `Content approval needed\nContent ID: ${row.content_id}\n\n${row.title || ''}\n${row.body || ''}\n\nOpen or copy the approval form URL:\n${approvalUrl}`;
return [{json:{...row,image_mode:IMAGE_MODE,approval_url:approvalUrl,approval_html:html,approval_plain:plain}}];
'@
$normalizeDecision = @'
const item = $json || {};
const original = $('Prepare Approval Message').first().json;
const value = v => typeof v === 'string' ? v : (v && typeof v === 'object' ? String(v.value || v.label || v.name || '') : String(v || ''));
const decision = value(item.Decision ?? item.decision ?? '').trim().toLowerCase();
const feedback = value(item.Feedback ?? item.feedback ?? '').trim();
return [{json:{...original,decision,feedback,timed_out:!['approve','reject'].includes(decision)}}];
'@
$writerInput = @'
const a = $('Normalize Approval Decision').first().json;
const c = $input.first()?.json || {};
const parseList = v => Array.isArray(v) ? v : String(v || '').split(',').map(x=>x.trim()).filter(Boolean);
if (!c.company || !c.platforms) throw new Error('AGY-03 could not load the client brief for the requested rewrite.');
return [{json:{task_id:a.task_id,client_id:a.client_id,brief:{company:c.company,industry:c.industry,tone:c.tone,audience:c.audience,goal:c.goal,platforms:parseList(c.platforms),brand_keywords:parseList(c.brand_keywords),banned_words:parseList(c.banned_words)},meta:{attempt:2,source_workflow:'AGY-03'},payload:{failed_items:[{content_id:a.content_id,platform:a.platform,title:a.title,body:a.body,hashtags:a.hashtags||'',seo_keywords:a.seo_keywords||'',image_prompt:a.image_prompt||'',image_url:'',qa_notes:a.feedback||'Approver requested a rewrite.'}]}}}];
'@
$postUrl = @'
const result = $('Publish Approved Text to Telegram').first().json;
const approval = $('Normalize Approval Decision').first().json;
const messageId = result.message_id || (result.result && result.result.message_id);
if (!messageId) throw new Error('Telegram publish response did not include a message ID.');
return [{json:{content_id:approval.content_id,status:'Published',published_at:new Date().toISOString(),post_url:`https://t.me/ai_agency_demo_2026/${messageId}`}}];
'@
$rewriteNotes = @'
const a = $('Normalize Approval Decision').first().json;
return [{json:{content_id:a.content_id,status:'Rejected',qa_notes:`Approver feedback: ${a.feedback || '(none provided)'}. One rewrite request sent to AGY-02.`}}];
'@
$normalizeInput = @'
const d = $json.body && typeof $json.body === 'object' ? $json.body : $json;
const id = String(d.content_id || d.contentId || '').trim();
if (!id) throw new Error('content_id is required');
return [{json:{content_id:id,task_id:String(d.task_id || ''),client_id:String(d.client_id || ''),brief:d.brief || {}}}];
'@

$approvalFields = @(
    @{fieldLabel='Decision';fieldType='dropdown';fieldOptions=@{values=@(@{option='Approve'},@{option='Reject'})};requiredField=$true},
    @{fieldLabel='Feedback';fieldType='textarea';requiredField=$false}
)
$nodes = @(
    (N 'agy03-trigger' 'When Executed by Another Workflow' 'n8n-nodes-base.executeWorkflowTrigger' 1.1 -920 0 @{inputSource='passthrough'}),
    (N 'agy03-normalize' 'Normalize Approval Input' 'n8n-nodes-base.code' 2 -680 0 @{mode='runOnceForAllItems';jsCode=$normalizeInput}),
    (N 'agy03-get' 'Get QA_Passed Content Row' 'n8n-nodes-base.dataTable' 1.1 -440 0 @{resource='row';operation='get';dataTableId=@{__rl=$true;mode='name';value='content_calendar'};matchType='allConditions';filters=@{conditions=@(@{keyName='content_id';condition='eq';keyValue='={{ $(''Normalize Approval Input'').first().json.content_id }}'},@{keyName='status';condition='eq';keyValue='QA_Passed'})};returnAll=$true;options=@{}}),
    (N 'agy03-select' 'Select QA_Passed Row' 'n8n-nodes-base.code' 2 -200 0 @{mode='runOnceForAllItems';jsCode=@'
const rows = $input.all().map(x => x.json);
const r = rows.find(x => x.content_id && x.status === 'QA_Passed');
if (!r) return [{json:{ok:false}}];
return [{json:{...r,task_id:r.task_id,client_id:r.client_id}}];
'@}),
    (N 'agy03-if-row' 'Eligible QA_Passed Row?' 'n8n-nodes-base.if' 2.2 40 0 @{options=@{};conditions=@{combinator='and';options=@{typeValidation='strict';leftValue='';version=2;caseSensitive=$true};conditions=@(@{leftValue='={{ $json.ok !== false && !!$json.content_id }}';rightValue=$true;id='agy03-row-ok';operator=@{type='boolean';operation='equals'}})}}),
    (N 'agy03-pending' 'Set Pending Approval' 'n8n-nodes-base.dataTable' 1.1 280 -120 @{resource='row';operation='update';dataTableId=@{__rl=$true;mode='name';value='content_calendar'};matchType='allConditions';filters=@{conditions=@(@{keyName='content_id';condition='eq';keyValue='={{ $json.content_id }}'},@{keyName='status';condition='eq';keyValue='QA_Passed'})};columns=@{mappingMode='defineBelow';value=@{status='Pending_Approval';image_url=''};schema=$calendarSchema[0..1]};options=@{}}),
    (N 'agy03-prepare-link' 'Prepare Approval Message' 'n8n-nodes-base.code' 2 520 -120 @{mode='runOnceForAllItems';jsCode=$formatApproval}),
    (N 'agy03-send-approval' 'Send Approval Link via Telegram' 'n8n-nodes-base.telegram' 1.2 760 -120 @{resource='message';operation='sendMessage';chatId='1184294849';text='={{ $json.approval_plain }}';additionalFields=@{appendAttribution=$false}} $tg),
    (N 'agy03-wait' 'Wait for Approval Form' 'n8n-nodes-base.wait' 1.1 1000 -120 @{resume='form';formTitle='={{ ''Approve content '' + $(''Prepare Approval Message'').first().json.content_id }}';formDescription='Review the post, then approve or reject it.';formFields=@{values=$approvalFields};responseMode='onReceived';limitWaitTime=$true;limitType='afterTimeInterval';resumeAmount=24;resumeUnit='hours';options=@{appendAttribution=$false}}),
    (N 'agy03-decision' 'Normalize Approval Decision' 'n8n-nodes-base.code' 2 1240 -120 @{mode='runOnceForAllItems';jsCode=$normalizeDecision}),
    (N 'agy03-if-timeout' 'Approval Timed Out?' 'n8n-nodes-base.if' 2.2 1480 -120 @{options=@{};conditions=@{combinator='and';options=@{typeValidation='strict';leftValue='';version=2;caseSensitive=$true};conditions=@(@{leftValue='={{ $json.timed_out }}';rightValue=$true;id='agy03-timeout';operator=@{type='boolean';operation='equals'}})}}),
    (N 'agy03-timeout-msg' 'Send Approval Reminder' 'n8n-nodes-base.telegram' 1.2 1720 -280 @{resource='message';operation='sendMessage';chatId='1184294849';text='={{ ''Reminder: content '' + $(''Normalize Approval Decision'').first().json.content_id + '' is still pending approval. Reopen the approval form link from the earlier message.'' }}';additionalFields=@{appendAttribution=$false}} $tg),
    (N 'agy03-if-approve' 'Decision Is Approve?' 'n8n-nodes-base.if' 2.2 1720 40 @{options=@{};conditions=@{combinator='and';options=@{typeValidation='strict';leftValue='';version=2;caseSensitive=$true};conditions=@(@{leftValue='={{ $json.decision }}';rightValue='approve';id='agy03-approve';operator=@{type='string';operation='equals'}})}}),
    (N 'agy03-claim' 'Claim Pending Approval Once' 'n8n-nodes-base.dataTable' 1.1 1960 -80 @{resource='row';operation='update';dataTableId=@{__rl=$true;mode='name';value='content_calendar'};matchType='allConditions';filters=@{conditions=@(@{keyName='content_id';condition='eq';keyValue='={{ $(''Normalize Approval Decision'').first().json.content_id }}'},@{keyName='status';condition='eq';keyValue='Pending_Approval'})};columns=@{mappingMode='defineBelow';value=@{status='Approved'};schema=@($calendarSchema[0])};options=@{}}),
    (N 'agy03-publish' 'Publish Approved Text to Telegram' 'n8n-nodes-base.telegram' 1.2 2200 -80 @{resource='message';operation='sendMessage';chatId='@ai_agency_demo_2026';text='={{ $(''Normalize Approval Decision'').first().json.body }}';additionalFields=@{appendAttribution=$false}} $tg),
    (N 'agy03-post-url' 'Build Published Record' 'n8n-nodes-base.code' 2 2440 -80 @{mode='runOnceForAllItems';jsCode=$postUrl}),
    (N 'agy03-published' 'Save Published Status and URL' 'n8n-nodes-base.dataTable' 1.1 2680 -80 @{resource='row';operation='update';dataTableId=@{__rl=$true;mode='name';value='content_calendar'};matchType='allConditions';filters=@{conditions=@(@{keyName='content_id';condition='eq';keyValue='={{ $json.content_id }}'},@{keyName='status';condition='eq';keyValue='Approved'})};columns=@{mappingMode='defineBelow';value=@{status='={{ $json.status }}';published_at='={{ $json.published_at }}';post_url='={{ $json.post_url }}'};schema=@($calendarSchema[0],$calendarSchema[3],$calendarSchema[4])};options=@{}}),
    (N 'agy03-reject' 'Save Rejection and Feedback' 'n8n-nodes-base.dataTable' 1.1 1960 160 @{resource='row';operation='update';dataTableId=@{__rl=$true;mode='name';value='content_calendar'};matchType='allConditions';filters=@{conditions=@(@{keyName='content_id';condition='eq';keyValue='={{ $(''Normalize Approval Decision'').first().json.content_id }}'},@{keyName='status';condition='eq';keyValue='Pending_Approval'})};columns=@{mappingMode='defineBelow';value=@{status='Rejected';qa_notes='={{ "Approver feedback: " + $("Normalize Approval Decision").first().json.feedback }}'};schema=@($calendarSchema[0],$calendarSchema[2])};options=@{}}),
    (N 'agy03-get-client' 'Load Client Brief for Rewrite' 'n8n-nodes-base.dataTable' 1.1 2200 360 @{resource='row';operation='get';dataTableId=@{__rl=$true;mode='name';value='clients'};matchType='allConditions';filters=@{conditions=@(@{keyName='client_id';condition='eq';keyValue='={{ $(''Normalize Approval Decision'').first().json.client_id }}'})};returnAll=$true;options=@{}}),
    (N 'agy03-writer-input' 'Build One Rewrite Request' 'n8n-nodes-base.code' 2 2440 160 @{mode='runOnceForAllItems';jsCode=$writerInput}),
    (N 'agy03-call-writer' 'Request One AGY-02 Rewrite' 'n8n-nodes-base.executeWorkflow' 1.2 2680 160 @{source='database';workflowId=@{__rl=$true;value='jLKJdLV03cVr0FRO';mode='id'};mode='once';options=@{waitForSubWorkflow=$true}}),
    (N 'agy03-retain-feedback' 'Retain Rejection Feedback' 'n8n-nodes-base.code' 2 2920 160 @{mode='runOnceForAllItems';jsCode=$rewriteNotes}),
    (N 'agy03-update-rewrite' 'Save Rewrite Feedback' 'n8n-nodes-base.dataTable' 1.1 3160 160 @{resource='row';operation='update';dataTableId=@{__rl=$true;mode='name';value='content_calendar'};matchType='allConditions';filters=@{conditions=@(@{keyName='content_id';condition='eq';keyValue='={{ $json.content_id }}'})};columns=@{mappingMode='defineBelow';value=@{status='={{ $json.status }}';qa_notes='={{ $json.qa_notes }}'};schema=@($calendarSchema[0],$calendarSchema[2])};options=@{}}),
    (N 'agy03-reject-message' 'Notify Rewrite Requested' 'n8n-nodes-base.telegram' 1.2 3160 160 @{resource='message';operation='sendMessage';chatId='1184294849';text='={{ ''Rejected post '' + $(''Normalize Approval Decision'').first().json.content_id + ''. One rewrite request was sent to AGY-02. Feedback: '' + ($(''Normalize Approval Decision'').first().json.feedback || ''(none provided)'') }}';additionalFields=@{appendAttribution=$false}} $tg),
    (N 'agy03-note' 'Workflow Notes' 'n8n-nodes-base.stickyNote' 1 -680 -420 @{content="## AGY-03 Approval & Publishing`nOne QA_Passed content item per run. Image mode is none. Sends the signed n8n Wait form link in Telegram, waits up to 24 hours, and publishes approved text once to @ai_agency_demo_2026. Rejections save feedback and request one AGY-02 rewrite.";height=180;width=520;color=7})
)
$connections=@{}
C $connections 'When Executed by Another Workflow' 0 'Normalize Approval Input'
C $connections 'Normalize Approval Input' 0 'Get QA_Passed Content Row'
C $connections 'Get QA_Passed Content Row' 0 'Select QA_Passed Row'
C $connections 'Select QA_Passed Row' 0 'Eligible QA_Passed Row?'
C $connections 'Eligible QA_Passed Row?' 0 'Set Pending Approval'
C $connections 'Set Pending Approval' 0 'Prepare Approval Message'
C $connections 'Prepare Approval Message' 0 'Send Approval Link via Telegram'
C $connections 'Send Approval Link via Telegram' 0 'Wait for Approval Form'
C $connections 'Wait for Approval Form' 0 'Normalize Approval Decision'
C $connections 'Normalize Approval Decision' 0 'Approval Timed Out?'
C $connections 'Approval Timed Out?' 0 'Send Approval Reminder'
C $connections 'Approval Timed Out?' 1 'Decision Is Approve?'
C $connections 'Decision Is Approve?' 0 'Claim Pending Approval Once'
C $connections 'Claim Pending Approval Once' 0 'Publish Approved Text to Telegram'
C $connections 'Publish Approved Text to Telegram' 0 'Build Published Record'
C $connections 'Build Published Record' 0 'Save Published Status and URL'
C $connections 'Decision Is Approve?' 1 'Save Rejection and Feedback'
C $connections 'Save Rejection and Feedback' 0 'Load Client Brief for Rewrite'
C $connections 'Load Client Brief for Rewrite' 0 'Build One Rewrite Request'
C $connections 'Build One Rewrite Request' 0 'Request One AGY-02 Rewrite'
C $connections 'Request One AGY-02 Rewrite' 0 'Retain Rejection Feedback'
C $connections 'Retain Rejection Feedback' 0 'Save Rewrite Feedback'
C $connections 'Save Rewrite Feedback' 0 'Notify Rewrite Requested'
$workflow=@{name='AGY-03 Approval & Social Publishing';nodes=$nodes;connections=$connections;settings=@{saveManualExecutions=$true;executionOrder='v1';timezone='Africa/Cairo';errorWorkflow='0alyxkcoCxrvOyQ3'}}
$workflow | ConvertTo-Json -Depth 100 | Set-Content -LiteralPath $outFile -Encoding utf8
"WROTE|$outFile"
