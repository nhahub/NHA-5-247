const { DatabaseSync } = require('node:sqlite');
const db = new DatabaseSync('/home/node/.n8n/database.sqlite');

const wf = db.prepare("SELECT id, name, nodes FROM workflow_entity WHERE id = 'dRsIHnkxygMlvtBs'").get();
if (wf) {
  let nodes = JSON.parse(wf.nodes);
  for (const n of nodes) {
    if (n.type.includes('emailReadImap')) {
      n.disabled = true;
      console.log('Disabled IMAP node:', n.name);
    }
  }
  db.prepare("UPDATE workflow_entity SET nodes = ? WHERE id = ?").run(JSON.stringify(nodes), wf.id);
  console.log('Saved AGY-04 without failing IMAP trigger.');
}
