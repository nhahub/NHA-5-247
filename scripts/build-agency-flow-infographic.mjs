import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const root = 'D:/Mustafa/Projects/friend-share';
const draft = path.join(root, '.presentation-draft');
const output = path.join(root, 'deliverables');
await fs.mkdir(draft, { recursive: true });
await fs.mkdir(output, { recursive: true });

const pres = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const slide = pres.slides.add();
slide.background.fill = '#07131F';

const c = {
  panel: '#0D2030', panel2: '#11283A', line: '#244052', muted: '#91A9BA',
  white: '#F3F9FD', teal: '#39D7CB', blue: '#56A9FF', gold: '#F5C46B',
  violet: '#B49CFF', green: '#8DE2A8',
};
let seq = 0;
function sh(name, geometry, x, y, w, h, fill = 'none', stroke = 'none', sw = 0) {
  return slide.shapes.add({ name: `${name}-${++seq}`, geometry,
    position: { left: x, top: y, width: w, height: h }, fill,
    line: { style: 'solid', fill: stroke, width: sw } });
}
function text(name, value, x, y, w, h, pt = 12, color = c.white, bold = false, align = 'left') {
  const s = sh(name, 'textbox', x, y, w, h);
  s.text = value;
  s.text.style = { typeface: 'Arial', fontSize: `${pt}pt`, color, bold,
    alignment: align, verticalAlignment: 'middle', insets: 0,
    autoFit: 'shrinkText', wrap: 'none' };
  return s;
}
function line(name, x1, y1, x2, y2, color = c.line, sw = 2) {
  return sh(name, 'line', x1, y1, x2 - x1, y2 - y1, 'none', color, sw);
}
function box(name, x, y, w, h, fill = c.panel, stroke = c.line, r = 14) {
  const s = sh(name, 'roundRect', x, y, w, h, fill, stroke, 1);
  s.borderRadius = r;
  return s;
}
function arrow(name, x, y, width = 20, color = c.teal) {
  line(`${name}-line`, x, y, x + width - 7, y, color, 2);
  sh(`${name}-tip`, 'chevron', x + width - 8, y - 5, 8, 10, color);
}
function icon(kind, x, y, color) {
  const p = (n, g, a, b, w, h, fill = 'none', st = color, sw = 1.8) =>
    sh(`${kind}-${n}`, g, x + a, y + b, w, h, fill, st, sw);
  if (kind === 'brief') {
    p('frame', 'roundRect', 1, 1, 23, 21); p('line1', 'line', 6, 8, 12, 0);
    p('line2', 'line', 6, 14, 15, 0); p('dot', 'ellipse', 18, 17, 3, 3, color, 'none', 0);
  } else if (kind === 'write') {
    p('page', 'roundRect', 3, 2, 18, 21); p('l1', 'line', 7, 8, 10, 0);
    p('l2', 'line', 7, 13, 10, 0); p('l3', 'line', 7, 18, 7, 0);
  } else if (kind === 'visual') {
    p('frame', 'roundRect', 1, 3, 23, 19); p('sun', 'ellipse', 17, 7, 3, 3, color, 'none', 0);
    p('mountain', 'triangle', 5, 11, 15, 9, 'none', color, 1.5);
  } else if (kind === 'publish') {
    p('circle', 'ellipse', 1, 1, 23, 23); p('stem', 'line', 7, 12, 10, 0);
    p('head', 'chevron', 14, 7, 7, 10, color, 'none', 0);
  } else if (kind === 'person') {
    p('head', 'ellipse', 8, 2, 8, 8); p('body', 'arc', 3, 11, 18, 12, 'none', color, 2);
  } else if (kind === 'screen') {
    p('rect', 'roundRect', 1, 2, 23, 17); p('bar', 'line', 5, 7, 15, 0);
    p('foot', 'line', 8, 23, 9, 0);
  } else if (kind === 'flow') {
    p('a', 'ellipse', 1, 8, 7, 7); p('b', 'ellipse', 17, 1, 7, 7);
    p('c', 'ellipse', 17, 17, 7, 7); p('ab', 'line', 8, 5, 9, 6);
    p('ac', 'line', 8, 13, 9, 7);
  } else if (kind === 'approve') {
    p('circle', 'ellipse', 1, 1, 23, 23);
    text('approve-check', '✓', x + 5, y + 4, 15, 17, 13, color, true, 'center');
  } else if (kind === 'store') {
    p('db', 'can', 2, 2, 20, 21); p('mid', 'line', 3, 10, 18, 0);
  } else if (kind === 'mail') {
    p('env', 'roundRect', 1, 4, 23, 17); p('flap', 'chevron', 4, 7, 17, 8, 'none', color, 1.5);
  }
}

// Header
sh('accent-bar', 'rect', 40, 38, 5, 42, c.teal);
text('Title', 'AGENCY FLOW', 58, 31, 630, 46, 31, c.white, true);
text('Subtitle', 'AI CONTENT & MARKETING AUTOMATION', 59, 77, 550, 18, 10, c.muted, true);
text('Program', 'DEPI', 879, 33, 360, 23, 16, c.teal, true, 'right');
text('Track', 'AI Automation by N8N', 879, 56, 360, 23, 13, c.white, true, 'right');
text('Header-tag', 'LOCAL SYSTEM  /  HUMAN APPROVAL', 879, 80, 360, 15, 8.5, c.muted, true, 'right');
line('header-rule', 40, 104, 1240, 104, c.line, 1);

// Horizontal client journey
text('Roadmap heading', 'CLIENT CONTENT JOURNEY', 40, 118, 350, 18, 10, c.teal, true);
const steps = [
  { x: 40, title: '01  Client brief', keys: 'Arabic portal, validated intake', kind: 'brief', color: c.blue },
  { x: 345, title: '02  Draft & QA', keys: 'AI copy, rules, limited rewrites', kind: 'write', color: c.violet },
  { x: 650, title: '03  Visual & review', keys: 'Cloudflare 512², human decision', kind: 'visual', color: c.gold },
  { x: 955, title: '04  Publish & report', keys: 'Telegram, status, weekly report', kind: 'publish', color: c.green },
];
steps.forEach((a, i) => {
  box(`roadmap-${i}`, a.x, 145, 285, 91);
  sh(`roadmap-edge-${i}`, 'rect', a.x, 145, 285, 3, a.color);
  icon(a.kind, a.x + 17, 163, a.color);
  text(`roadmap-title-${i}`, a.title, a.x + 55, 157, 214, 27, 14, c.white, true);
  text(`roadmap-key-${i}`, a.keys, a.x + 17, 200, 251, 20, 10, c.muted);
  if (i < 3) arrow(`roadmap-arrow-${i}`, a.x + 287, 190, 16);
});

// Actual architecture
text('Architecture heading', 'SYSTEM ARCHITECTURE', 40, 257, 350, 18, 10, c.teal, true);
const nodes = [
  { x: 40, w: 145, title: 'CLIENT', sub: 'Brief / lead form', kind: 'person', color: c.blue },
  { x: 213, w: 162, title: 'PORTAL', sub: 'HTML  CSS  JavaScript', kind: 'screen', color: c.blue },
  { x: 404, w: 280, title: 'n8n WORKFLOWS', sub: 'Intake  Writer  QA  Approval', kind: 'flow', color: c.violet },
  { x: 713, w: 162, title: 'HUMAN REVIEW', sub: 'Approve / reject', kind: 'approve', color: c.gold },
  { x: 904, w: 336, title: 'RESULTS', sub: 'Telegram  Status page  Weekly report', kind: 'publish', color: c.green },
];
nodes.forEach((n, i) => {
  box(`arch-node-${i}`, n.x, 283, n.w, 86, c.panel2, n.color, 12);
  icon(n.kind, n.x + 14, 296, n.color);
  text(`arch-title-${i}`, n.title, n.x + 47, 294, n.w - 56, 23, 12, c.white, true);
  text(`arch-sub-${i}`, n.sub, n.x + 14, 328, n.w - 25, 25, 10, c.muted);
  if (i < nodes.length - 1) arrow(`arch-arrow-${i}`, n.x + n.w + 3, 326, 23);
});
line('arch-shared-stem', 540, 369, 540, 382, c.line, 2);
line('arch-shared-spine', 230, 382, 1090, 382, c.line, 2);
for (const x of [230, 547, 800, 1090]) line(`service-connector-${x}`, x, 382, x, 394, c.line, 2);
box('ai-gateway-box', 40, 394, 385, 68, c.panel, c.line, 11);
text('ai-gateway', 'AGY-00  AI GATEWAY', 54, 401, 357, 22, 12, c.white, true);
text('ai-models', 'OpenRouter :free    Groq    Gemini', 54, 429, 357, 20, 10, c.muted);
box('cloudflare-box', 440, 394, 215, 68, c.panel, c.line, 11);
text('cloudflare', 'CLOUDFLARE AI', 454, 401, 187, 22, 12, c.white, true);
text('cloudflare-sub', 'Lucid Origin, 512 × 512', 454, 429, 187, 20, 10, c.muted);
box('store-box', 670, 394, 260, 68, c.panel, c.line, 11);
icon('store', 681, 411, c.teal);
text('store', 'n8n DATA TABLES', 715, 402, 204, 22, 12, c.white, true);
text('store-sub', 'Clients  Tasks  Content  Leads', 715, 430, 204, 19, 10, c.muted);
box('leads-box', 945, 394, 295, 68, c.panel, c.line, 11);
icon('mail', 958, 412, c.green);
text('leads', 'LEADS & EMAIL', 992, 402, 233, 22, 12, c.white, true);
text('leads-sub', 'AGY-04, SMTP, Gmail replies', 992, 430, 233, 19, 10, c.muted);

// Separate AI modules
text('AI heading', 'AI COMPONENTS', 40, 480, 220, 18, 10, c.teal, true);
const ai = ['Content drafting', 'QA review', 'Visual prompt', 'Lead scoring', 'Report summary'];
let ax = 40;
ai.forEach((v, i) => {
  const w = [205, 170, 170, 170, 190][i];
  box(`ai-${i}`, ax, 507, w, 35, c.panel2, c.line, 9);
  sh(`ai-dot-${i}`, 'ellipse', ax + 11, 521, 7, 7, [c.blue, c.violet, c.gold, c.green, c.teal][i]);
  text(`ai-text-${i}`, v, ax + 25, 513, w - 33, 23, 11, c.white, true);
  ax += w + 13;
});

// Technologies explicitly in the current project
text('Stack heading', 'TECH STACK', 40, 556, 160, 17, 10, c.teal, true);
const tech = ['HTML / CSS / JS', 'Docker', 'n8n', 'Data Tables', 'OpenRouter', 'Groq', 'Gemini', 'Cloudflare AI', 'Telegram', 'Gmail / SMTP'];
let bx = 175;
tech.forEach((v, i) => {
  const widths = [105, 62, 48, 91, 84, 49, 56, 102, 74, 100];
  box(`tech-${i}`, bx, 550, widths[i], 29, c.panel, c.line, 8);
  text(`tech-text-${i}`, v, bx + 7, 555, widths[i] - 14, 18, 8.5, c.white, true, 'center');
  bx += widths[i] + 8;
});

// Exact phase names from the project specification
text('Timeline heading', 'DEVELOPMENT TIMELINE', 40, 591, 250, 18, 10, c.teal, true);
const phases = ['Discovery', 'Foundations', 'Intake', 'Content + QA', 'Visuals + Approval', 'Email + Leads', 'Reporting', 'Integration', 'Docs + export'];
const tw = 1200 / 9;
line('timeline-line', 51, 626, 1232, 626, c.line, 2);
phases.forEach((p, i) => {
  const x = 40 + i * tw;
  sh(`phase-dot-${i}`, 'ellipse', x + 3, 620, 12, 12, i === 8 ? c.teal : c.blue);
  text(`phase-${i}`, p, x, 641, tw - 7, 20, 9, c.white, i === 8);
});

line('footer-rule', 40, 677, 1240, 677, c.line, 1);
text('outcomes-label', 'PROJECT OUTCOMES', 40, 689, 175, 20, 10, c.teal, true);
text('outcomes', 'Arabic portal     n8n workflows     Telegram publication     Client status     Weekly reports     Documentation', 215, 689, 1025, 20, 10, c.white, true);

slide.speakerNotes.text = 'Sources: PROJECT_SPEC.md, Section 9 Build Order; docs/workflows.md, Workflow catalog; README.md, Local deployment and client portal. The current AGY-03 uses Cloudflare Lucid Origin at 512 × 512. The older presentation source still describes a Pollinations path and was not used for the visual stack.';

const png = await pres.export({ slide, format: 'png', scale: 1.5 });
await fs.writeFile(path.join(output, 'Agency_Flow_Infographic.png'), new Uint8Array(await png.arrayBuffer()));
const pptx = await PresentationFile.exportPptx(pres);
await pptx.save(path.join(output, 'Agency_Flow_Infographic.pptx'));
console.log(JSON.stringify({ slides: pres.slides.items.length, shapes: slide.shapes.items.length }));
