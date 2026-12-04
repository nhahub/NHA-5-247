const { DatabaseSync } = require('node:sqlite');
const db = new DatabaseSync('/home/node/.n8n/database.sqlite');
const tables = db.prepare("SELECT name FROM sqlite_master WHERE type='table'").all();
console.log('Tables:', tables.map(t => t.name));

const dt = db.prepare("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%data%'").all();
console.log('Data tables related:', dt);
