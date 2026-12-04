const { DatabaseSync } = require('node:sqlite');
const db = new DatabaseSync('/home/node/.n8n/database.sqlite');

// Query AGY workflows
const rows = db.prepare("SELECT id, name, active FROM workflow_entity WHERE name LIKE 'AGY%' OR name LIKE 'WF3%'").all();
console.log('Workflows in DB:', rows);

// Activate production workflows (except test harness AGY-98)
const updateStmt = db.prepare("UPDATE workflow_entity SET active = 1 WHERE id = ?");
for (const r of rows) {
  if (!r.name.includes('AGY-98')) {
    updateStmt.run(r.id);
    console.log(`Activated: ${r.name} (${r.id})`);
  }
}
