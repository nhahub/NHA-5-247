const fs = require('node:fs');
const path = require('node:path');

const input = process.argv[2];
const destination = process.argv[3];
if (!input || !destination) throw new Error('Usage: node scripts/rebuild-lead-workflows.cjs <original AGY-04 export> <output directory>');
const source = JSON.parse(fs.readFileSync(input, 'utf8'));
const original = Array.isArray(source) ? source[0] : source;
const byId = id => {
  const node = original.nodes.find(node => node.id === 'agy04-' + id);
  if (!node) throw new Error('Missing compatibility node: ' + id);
  return structuredClone(node);
};
const edge = node => ({ node: node.name, type: 'main', index: 0 });
const connect = (workflow, from, to, output = 0) => {
  const main = (workflow.connections[from.name] ??= { main: [] }).main;
  while (main.length <= output) main.push([]);
  main[output] = to ? [edge(to)] : [];
};
const code = (id, name, fn, position) => ({
  id, name, position, type: 'n8n-nodes-base.code', typeVersion: 2,
  parameters: { mode: 'runOnceForAllItems', jsCode: 'return (' + fn.toString() + ')();' },
});

// Keep the form/webhook contract, existing lead IDs, and the email templates.
const capture = {
  id: original.id, name: original.name,
  settings: { ...original.settings },
  nodes: original.nodes.filter(n => !/(?:^agy04-(?:imap|gmail-poll|existing-start|finish-start|wants-start)$|^agy04-(?:reply-|prepare-start|send-start|save-start))/.test(n.id)).map(n => structuredClone(n)),
  connections: {},
};
const captureNames = new Set(capture.nodes.map(n => n.name));
for (const [name, connection] of Object.entries(original.connections)) {
  if (!captureNames.has(name)) continue;
  capture.connections[name] = { main: connection.main.map(branch => branch.filter(link => captureNames.has(link.node))) };
}
const note = capture.nodes.find(n => n.id === 'agy04-note');
note.parameters.content = '## Lead capture and follow-up\nWebsite form and webhook → validate → score → save → welcome email. Both follow-ups recheck opt-outs and look for replies immediately before sending. Gmail errors skip the follow-up. AGY-09 checks the inbox independently.';
const poll = byId('gmail-poll');
for (const step of [1, 2]) {
  const eligible = byId('if-follow' + step);
  const send = byId('follow' + step + '-send');
  const prepared = byId('prep-follow' + step);
  const lookup = { ...structuredClone(poll), id: 'agy04-check-replies-' + step, name: 'Verify Inbox Before Follow-up ' + step,
    position: [eligible.position[0] + 210, eligible.position[1] - 220],
    alwaysOutputData: true, retryOnFail: true, maxTries: 3, waitBetweenTries: 3000, onError: 'continueErrorOutput' };
  lookup.parameters.limit = 1;
  lookup.parameters.filters.q = "={{ 'in:anywhere newer_than:14d -in:sent -in:drafts -in:trash from:' + JSON.stringify($json.to_email) + ' subject:' + $json.lead_id }}";
  const gate = code('agy04-no-reply-' + step, 'Allow Follow-up ' + step + ' Only With No Reply', function () {
    return $input.all().length === 1 && Object.keys($input.first().json).length === 0
      ? [{ json: $('PREPARED').first().json, pairedItem: { item: 0 } }] : [];
  }, [eligible.position[0] + 420, eligible.position[1] - 220]);
  gate.parameters.jsCode = gate.parameters.jsCode.replace('PREPARED', prepared.name);
  capture.nodes.push(lookup, gate);
  connect(capture, eligible, lookup);
  connect(capture, lookup, gate);
  connect(capture, gate, send);
}

const schedule = byId('imap');
schedule.name = 'Check Gmail Every Five Minutes';
schedule.parameters.rule.interval[0].minutesInterval = 5;
poll.name = 'Read Recent Campaign Replies';
poll.parameters.limit = 100;
poll.parameters.filters.q = 'in:anywhere newer_than:14d -in:sent -in:drafts -in:trash ' +
  poll.parameters.filters.q.replace(/^.*?(?=\{)/, '');
poll.retryOnFail = true;
poll.maxTries = 3;
poll.waitBetweenTries = 5000;
const sent = byId('existing-start');
sent.name = 'Read Previously Claimed or Sent START Emails';
sent.parameters.filters.conditions = [{ keyName: 'type', condition: 'eq', keyValue: 'start_next_step' }];
const once = code('agy09-once', 'Start Single Gmail Read', function () { return [{ json: {} }]; }, [0, 0]);

const parse = code('agy09-parse', 'Extract Campaign Replies', function () {
  const prior = new Set($('Read Previously Claimed or Sent START Emails').all().map(({ json }) => json.email_id));
  const replies = new Map();
  for (const [index, { json: mail }] of $input.all().entries()) {
    const labels = mail.labelIds ?? [];
    if (labels.some(label => ['SENT', 'DRAFT', 'TRASH'].includes(label))) continue;
    const headers = Object.fromEntries(Object.entries(mail.headers ?? {}).map(([key, value]) =>
      [key.toLowerCase(), String(value).replace(new RegExp('^' + key + ':\\s*', 'i'), '').trim()]));
    const email = String(mail.from?.value?.[0]?.address ?? '').trim().toLowerCase();
    const id = /\[(LD-[A-Z0-9]+)\]/i.exec(String(mail.subject ?? ''))?.[1].toUpperCase();
    if (!email || !id || !mail.id || !(headers['in-reply-to'] || headers.references)) continue;
    if (headers['auto-submitted'] && !/^no$/i.test(headers['auto-submitted'])) continue;
    if (/bulk|junk|list/i.test(headers.precedence ?? '')) continue;
    const html = String(mail.html ?? '').split(/<blockquote\b|<div\b[^>]*class=["'][^"']*\bgmail_quote\b/i)[0]
      .replace(/<(head|style)\b[\s\S]*?<\/\1>/gi, '').replace(/<br\b[^>]*>|<\/(?:p|div|li)>/gi, '\n').replace(/<[^>]+>/g, '').replace(/&nbsp;|&#160;/gi, ' ');
    const line = (String(mail.text ?? '').trim() || html).split(/\r?\n/)
      .map(value => value.replace(/\p{Cf}/gu, '').trim()).find(Boolean) ?? '';
    const start = /^(?:start|ابدأ|ابدا)(?=$|[\s:,.!؟—-])/iu.test(line);
    if (labels.includes('SPAM') && !(start && /^mx\.google\.com\s*;/i.test(headers['authentication-results'] ?? '')
      && /\bdmarc=pass\b/i.test(headers['authentication-results']))) continue;
    const key = id + '|' + email;
    const reply = { lead_id: id, email, message_id: mail.id, start: start && !prior.has('EM-' + id + '-start'), arabic: /[\u0600-\u06ff]/.test(line) };
    if (!replies.has(key) || (reply.start && !replies.get(key).json.start)) replies.set(key, { json: reply, pairedItem: { item: index } });
  }
  return [...replies.values()];
}, [0, 0]);
const lookup = byId('reply-get');
const select = byId('reply-select');
select.parameters.jsCode = `const reply = $('Extract Campaign Replies').item.json;
const status = String($json.status ?? '').toLowerCase();
const unsubscribed = ['true', '1'].includes(String($json.unsubscribed).toLowerCase()) || status === 'unsubscribed';
const known = Boolean($json.lead_id && !unsubscribed && status !== 'start_requested' && (reply.start || status !== 'replied'));
return { json: { ...reply, known, previous_status: $json.status, client_id: $json.client_id, next_status: reply.start ? 'start_requested' : 'replied' } };`;
const build = byId('prepare-start');
build.parameters.jsCode = build.parameters.jsCode.replace("const campaign = $('Normalize Gmail Lead Replies').item.json;", 'const campaign = reply;');
const send = byId('send-start');
const smtp = byId('welcome-send');
send.type = smtp.type;
send.typeVersion = smtp.typeVersion;
send.credentials = smtp.credentials;
send.parameters = {
  fromEmail: smtp.parameters.fromEmail.replace('={{ $json.from_email }}', "={{ $('Build Getting Started Email').item.json.from_email }}"),
  toEmail: '={{ $json.email }}', subject: '={{ $json.subject }}', text: '={{ $json.message }}',
  emailFormat: 'text', options: { appendAttribution: false },
};
build.parameters.jsCode = build.parameters.jsCode.replace('subject,message', "from_email:'agency@example.com',subject,message");

const head = [schedule, sent, once, poll, parse, lookup, select, byId('reply-if'), byId('reply-update'), byId('reply-log-code'), byId('reply-log'), byId('wants-start')];
const tail = [build, send, byId('prepare-start-log'), byId('save-start-log'), byId('finish-start')];
const inbox = {
  id: 'AGY09LeadReplies', name: 'AGY-09 Gmail Lead Replies', connections: {},
  settings: { timezone: original.settings.timezone, executionOrder: 'v1', executionTimeout: 180,
    saveDataErrorExecution: 'none', saveDataSuccessExecution: 'none', saveManualExecutions: false },
  nodes: [...head, ...tail],
};
inbox.nodes.forEach((node, i) => { node.position = [i * 230 - 1300, 0]; });
inbox.nodes.slice(0, -1).forEach((node, i) => connect(inbox, node, inbox.nodes[i + 1]));

fs.mkdirSync(destination, { recursive: true });
for (const [filename, workflow] of [['AGY-04-email-leads.json', capture], ['AGY-09-gmail-lead-replies.json', inbox]]) {
  fs.writeFileSync(path.join(destination, filename), JSON.stringify(workflow, null, 2) + '\n');
}
