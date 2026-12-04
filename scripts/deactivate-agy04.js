const { DatabaseSync } = require('node:sqlite');
const db = new DatabaseSync('/home/node/.n8n/database.sqlite');
db.prepare("UPDATE workflow_entity SET active = 0 WHERE id = 'dRsIHnkxygMlvtBs'").run();
console.log('Deactivated AGY-04 in workflow_entity');
try {
  db.prepare("DELETE FROM workflow_published_version WHERE workflowId = 'dRsIHnkxygMlvtBs'").run();
  console.log('Removed from workflow_published_version');
} catch (e) {
  console.log('Note on published version:', e.message);
}
