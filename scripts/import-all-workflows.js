const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const workflowMap = [
  { file: 'agy-00-llm-gateway.json', id: 'AQ1a4M5yvI8pcBac' },
  { file: 'AGY-01-client-intake-router.json', id: 'Uq10mfypvwlpXspK' },
  { file: 'AGY-02-content-writer.json', id: 'jLKJdLV03cVr0FRO' },
  { file: 'AGY-03-approval-publishing-with-visual-prompt.json', id: 'KhZJfDS6TTQLje3k' },
  { file: 'AGY-04-email-leads.json', id: 'dRsIHnkxygMlvtBs' },
  { file: 'AGY-05-qa-check.json', id: 'cmrT3lBqAqZ9BSIN' },
  { file: 'AGY-05b-qa-round.json', id: 'HR9VwVBYxuNA9uXU' },
  { file: 'AGY-06-weekly-report.json', id: 'vFvP1qWyLzbDigL7' },
  { file: 'AGY-07-client-status-page.json', id: 'UhR2xRma1AoxpAXs' },
  { file: 'agy-98-error-handler-test.json', id: 'GtK024IjMv38oy31' },
  { file: 'agy-99-error-handler.json', id: '0alyxkcoCxrvOyQ3' },
  { file: 'wf3-visual-creator-and-publishing.json', id: 'WF3VisualCreator' }
];

const workflowsDir = path.join(__dirname, '..', 'workflows');
const allWorkflows = [];

for (const item of workflowMap) {
  const fullPath = path.join(workflowsDir, item.file);
  if (!fs.existsSync(fullPath)) {
    console.warn(`File not found: ${fullPath}`);
    continue;
  }
  const content = JSON.parse(fs.readFileSync(fullPath, 'utf8'));
  content.id = item.id;
  allWorkflows.push(content);
}

const exportBundlePath = path.join(__dirname, 'all-agy-workflows.json');
fs.writeFileSync(exportBundlePath, JSON.stringify(allWorkflows, null, 2), 'utf8');
console.log(`Bundled ${allWorkflows.length} workflows to ${exportBundlePath}`);
