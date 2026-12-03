const { DatabaseSync } = require('node:sqlite');
const db = new DatabaseSync('/home/node/.n8n/database.sqlite');

const creds = db.prepare('SELECT id, name, type FROM credentials_entity').all();
console.log('Available credentials in n8n:');
for (const c of creds) {
  console.log(` - ${c.name} (${c.type}): ${c.id}`);
}

const telegramCred = creds.find(c => c.name === 'Telegram account') || creds.find(c => c.type === 'telegramApi');
const groqCred = creds.find(c => c.name.startsWith('Groq')) || creds.find(c => c.type === 'groqApi');
const openRouterCred = creds.find(c => c.name.startsWith('OpenRouter')) || creds.find(c => c.type === 'openRouterApi');
const geminiCred = creds.find(c => c.name.startsWith('Google Gemini')) || creds.find(c => c.type === 'googlePalmApi');
const sheetsCred = creds.find(c => c.name.startsWith('Google Sheets')) || creds.find(c => c.type === 'googleSheetsOAuth2Api');

console.log('\nMapped IDs:');
console.log('Telegram:', telegramCred ? telegramCred.id : 'NOT FOUND');
console.log('Groq:', groqCred ? groqCred.id : 'NOT FOUND');
console.log('OpenRouter:', openRouterCred ? openRouterCred.id : 'NOT FOUND');
console.log('Gemini:', geminiCred ? geminiCred.id : 'NOT FOUND');
console.log('Google Sheets:', sheetsCred ? sheetsCred.id : 'NOT FOUND');

// Update workflow nodes with mapped credentials
const workflows = db.prepare("SELECT id, name, nodes FROM workflow_entity WHERE name LIKE 'AGY%' OR name LIKE 'WF3%'").all();
const updateWfStmt = db.prepare("UPDATE workflow_entity SET nodes = ? WHERE id = ?");

let updatedCount = 0;
for (const wf of workflows) {
  let nodes = JSON.parse(wf.nodes);
  let changed = false;

  for (const node of nodes) {
    if (node.credentials) {
      if (node.credentials.telegramApi && telegramCred) {
        node.credentials.telegramApi.id = telegramCred.id;
        node.credentials.telegramApi.name = telegramCred.name;
        changed = true;
      }
      if (node.credentials.groqApi && groqCred) {
        node.credentials.groqApi.id = groqCred.id;
        node.credentials.groqApi.name = groqCred.name;
        changed = true;
      }
      if (node.credentials.openRouterApi && openRouterCred) {
        node.credentials.openRouterApi.id = openRouterCred.id;
        node.credentials.openRouterApi.name = openRouterCred.name;
        changed = true;
      }
      if (node.credentials.googlePalmApi && geminiCred) {
        node.credentials.googlePalmApi.id = geminiCred.id;
        node.credentials.googlePalmApi.name = geminiCred.name;
        changed = true;
      }
      if (node.credentials.googleSheetsOAuth2Api && sheetsCred) {
        node.credentials.googleSheetsOAuth2Api.id = sheetsCred.id;
        node.credentials.googleSheetsOAuth2Api.name = sheetsCred.name;
        changed = true;
      }
    }
  }

  if (changed) {
    updateWfStmt.run(JSON.stringify(nodes), wf.id);
    console.log(`Updated credentials in workflow: ${wf.name} (${wf.id})`);
    updatedCount++;
  }
}

console.log(`Updated credentials in ${updatedCount} workflows.`);
