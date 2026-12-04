const fs = require('fs');
const path = require('path');

const filePath = path.join(__dirname, '..', 'workflows', 'AGY-03-approval-publishing.json');
const wf = JSON.parse(fs.readFileSync(filePath, 'utf8'));

// 1. Add Build Image URL (Pollinations.ai)
const buildImageNode = {
  id: 'agy03-build-image-url',
  name: 'Build Image URL (Pollinations.ai)',
  type: 'n8n-nodes-base.code',
  typeVersion: 2,
  position: [160, -120],
  parameters: {
    mode: 'runOnceForAllItems',
    jsCode: `const row = $input.first().json;
const prompt = (row.image_prompt || row.body || row.title || '').trim().replace(/\\s+/g, ' ').slice(0, 400);
const safePrompt = prompt || 'Modern creative digital marketing visual';
const seed = Math.floor(Math.random() * 100000);
const url = 'https://image.pollinations.ai/prompt/' + encodeURIComponent(safePrompt) + '?width=1024&height=1024&nologo=true&seed=' + seed;
return [{ json: { ...row, image_prompt: safePrompt, image_url: url } }];`
  }
};

if (!wf.nodes.find(n => n.id === 'agy03-build-image-url')) {
  wf.nodes.push(buildImageNode);
}

// 2. Update Set Pending Approval
const pendingNode = wf.nodes.find(n => n.id === 'agy03-pending');
if (pendingNode) {
  pendingNode.position = [380, -120];
  pendingNode.parameters.columns.value = {
    image_url: '={{ $json.image_url }}',
    image_prompt: '={{ $json.image_prompt }}',
    status: 'Pending_Approval'
  };
  const colSchema = pendingNode.parameters.columns.schema || [];
  if (!colSchema.find(c => c.id === 'image_prompt')) {
    colSchema.push({
      display: true,
      canBeUsedToMatch: false,
      displayName: 'image_prompt',
      defaultMatch: false,
      required: false,
      id: 'image_prompt',
      type: 'string'
    });
  }
}

// 3. Update Prepare Approval Message
const prepNode = wf.nodes.find(n => n.id === 'agy03-prepare-link');
if (prepNode) {
  prepNode.position = [600, -120];
  prepNode.parameters.jsCode = `const IMAGE_MODE = 'pollinations';
const row = $('Set Pending Approval').first()?.json || $('Build Image URL (Pollinations.ai)').first()?.json || {};
if (!row.content_id) return [{json:{ok:false,error:'No QA_Passed content row was found.'}}];
const rawUrl = String($execution.resumeFormUrl || '');
if (!rawUrl) throw new Error('Wait form URL is unavailable before approval message.');
const approvalUrl = rawUrl.replace('localhost:5678','localhost:5679').replace(':5678',':5679');
const esc = v => String(v ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\"/g,'&quot;');
const htmlUrl = approvalUrl.replace(/&/g,'&amp;').replace(/\"/g,'&quot;');
const imageUrl = row.image_url || '';
const html = \`<b>Content approval needed (with visual)</b>\\nContent ID: <code>\${esc(row.content_id)}</code>\\nPlatform: <b>\${esc(row.platform || '')}</b>\\n\\n\${esc(row.title || '')}\\n\${esc(row.body || '')}\\n\\nImage preview: \${esc(imageUrl)}\\n\\n<a href="\${htmlUrl}">Open approval form</a>\\nIf the link is not clickable, copy this line:\\n\${esc(approvalUrl)}\`;
const plain = \`Content approval needed (with visual)\\nContent ID: \${row.content_id}\\nPlatform: \${row.platform || ''}\\n\\n\${row.title || ''}\\n\${row.body || ''}\\n\\nImage Preview URL:\\n\${imageUrl}\\n\\nOpen or copy the approval form URL:\\n\${approvalUrl}\`;
return [{json:{...row,image_mode:IMAGE_MODE,image_url:imageUrl,approval_url:approvalUrl,approval_html:html,approval_plain:plain}}];`;
}

// 4. Update Publish node to sendPhoto with caption
const pubNode = wf.nodes.find(n => n.id === 'agy03-publish');
if (pubNode) {
  pubNode.name = 'Publish Approved Post with Visual to Telegram';
  pubNode.parameters = {
    chatId: '@ai_agency_demo_2026',
    operation: 'sendPhoto',
    file: '={{ $(\'Normalize Approval Decision\').first().json.image_url || "https://image.pollinations.ai/prompt/marketing%20content?width=1024&height=1024&nologo=true" }}',
    resource: 'message',
    additionalFields: {
      caption: '={{ ($(\'Normalize Approval Decision\').first().json.body + ($(\'Normalize Approval Decision\').first().json.hashtags ? "\\n\\n" + $(\'Normalize Approval Decision\').first().json.hashtags : "")).slice(0, 1000) }}',
      appendAttribution: false
    }
  };
}

// 5. Update connections
wf.connections['Eligible QA_Passed Row?'] = {
  main: [[{ node: 'Build Image URL (Pollinations.ai)', type: 'main', index: 0 }]]
};
wf.connections['Build Image URL (Pollinations.ai)'] = {
  main: [[{ node: 'Set Pending Approval', type: 'main', index: 0 }]]
};
wf.connections['Set Pending Approval'] = {
  main: [[{ node: 'Prepare Approval Message', type: 'main', index: 0 }]]
};

wf.connections['Claim Pending Approval Once'] = {
  main: [[{ node: 'Publish Approved Post with Visual to Telegram', type: 'main', index: 0 }]]
};
delete wf.connections['Publish Approved Text to Telegram'];
wf.connections['Publish Approved Post with Visual to Telegram'] = {
  main: [[{ node: 'Build Published Record', type: 'main', index: 0 }]]
};

// Update Post Record extraction
const postRecordNode = wf.nodes.find(n => n.id === 'agy03-post-url');
if (postRecordNode) {
  postRecordNode.parameters.jsCode = `const result = $('Publish Approved Post with Visual to Telegram').first().json;
const approval = $('Normalize Approval Decision').first().json;
const messageId = result.message_id || (result.result && result.result.message_id);
if (!messageId) throw new Error('Telegram publish response did not include a message ID.');
return [{json:{content_id:approval.content_id,status:'Published',published_at:new Date().toISOString(),post_url:\`https://t.me/ai_agency_demo_2026/\${messageId}\`}}];`;
}

fs.writeFileSync(filePath, JSON.stringify(wf, null, 2), 'utf8');
console.log('SUCCESS: AGY-03 updated with Pollinations.ai image generator.');
