const { DatabaseSync } = require('node:sqlite');
const db = new DatabaseSync('/home/node/.n8n/database.sqlite');
console.log('data_table columns:', db.prepare('PRAGMA table_info(data_table)').all());
console.log('data_table_column columns:', db.prepare('PRAGMA table_info(data_table_column)').all());
