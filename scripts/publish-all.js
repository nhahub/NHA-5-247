const { execSync } = require('child_process');

const workflowIds = [
  'AQ1a4M5yvI8pcBac',
  'Uq10mfypvwlpXspK',
  'jLKJdLV03cVr0FRO',
  'KhZJfDS6TTQLje3k',
  'dRsIHnkxygMlvtBs',
  'cmrT3lBqAqZ9BSIN',
  'HR9VwVBYxuNA9uXU',
  'vFvP1qWyLzbDigL7',
  'UhR2xRma1AoxpAXs',
  '0alyxkcoCxrvOyQ3',
  'WF3VisualCreator'
];

for (const id of workflowIds) {
  try {
    console.log(`Publishing workflow ${id}...`);
    const out = execSync(`docker exec n8n n8n publish:workflow --id=${id}`, { encoding: 'utf8' });
    console.log(out.trim());
  } catch (err) {
    console.error(`Error publishing ${id}:`, err.message);
  }
}

console.log('Done publishing all workflows.');
