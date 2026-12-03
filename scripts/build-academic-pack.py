"""Build the editable academic handover pack from verified local project facts."""
from pathlib import Path
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pptx import Presentation
from pptx.util import Inches as PI, Pt as PP
from pptx.dml.color import RGBColor as PC
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'deliverables'
OUT.mkdir(exist_ok=True)
TITLE = 'AI Content & Marketing Automation Agency'
TEAM_ID = 'Team_5_ALX5_AIS9_S2'
BLUE = RGBColor(25, 47, 91)

def setup(title, subtitle=None, team_mark=True):
    d = Document()
    sec = d.sections[0]
    sec.top_margin = Inches(.8); sec.bottom_margin = Inches(.75)
    sec.left_margin = Inches(.85); sec.right_margin = Inches(.85)
    styles = d.styles
    for name, size in [('Normal', 11), ('Title', 18), ('Heading 1', 15), ('Heading 2', 12)]:
        s = styles[name]
        s.font.name = 'Times New Roman'; s.font.size = Pt(size)
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.paragraph_format.space_after = Pt(6)
    styles['Title'].font.bold = True
    for border in styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):
        border.set(qn('w:val'), 'nil')
    d.add_paragraph(title, 'Title')
    if team_mark:
        team = d.add_paragraph(TEAM_ID)
        team.runs[0].bold = True
        team.runs[0].font.size = Pt(10)
        foot = sec.footer.paragraphs[0]
        foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
        foot.add_run(TEAM_ID).font.size = Pt(9)
    if subtitle: d.add_paragraph(subtitle)
    return d

def para(d, text='', style=None): return d.add_paragraph(text, style)
def h(d, text, level=1): d.add_heading(text, level)
def bullets(d, items):
    for x in items: d.add_paragraph(x, 'List Bullet')
def numbered(d, items):
    for x in items: d.add_paragraph(x, 'List Number')
def table(d, headers, rows, widths=None):
    t=d.add_table(rows=1, cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,x in enumerate(headers): t.rows[0].cells[i].text=x
    for row in rows:
        cells=t.add_row().cells
        for i,x in enumerate(row): cells[i].text=str(x)
    for i,row in enumerate(t.rows):
        for j,c in enumerate(row.cells):
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(2)
                for run in p.runs:
                    run.font.name='Times New Roman'; run.font.size=Pt(9 if len(headers)>3 else 10)
                    if i==0: run.font.bold=True
            if i==0:
                tcPr=c._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd'); sh.set(qn('w:fill'),'E8EDF5'); tcPr.append(sh)
    if widths:
        for row in t.rows:
            for i,w in enumerate(widths): row.cells[i].width=Inches(w)
    d.add_paragraph('')
    return t

def save(d, filename):
    p=OUT/filename; d.save(p); print(p)

# Project timeline: durations are planning estimates, not claimed historical dates.
d=setup('Project Timeline', TITLE + ' | Suggested eight-week academic schedule')
para(d,'This schedule organizes the eight phases already defined in the project specification. Week numbers are planning estimates, not lecturer deadlines or claims about the dates of completed work.')
table(d,['Week','Phase','Work','Exit evidence'],[
('1','Foundation','Confirm scope, roles, existing n8n instance, Data Tables, credentials and free-model gateway.','Architecture and data model approved within the team.'),
('2','Client intake','Build the client brief, field validation, account upsert and task creation.','Valid and invalid brief tests pass.'),
('3','Content and QA','Create the writer, quality checks, targeted rewrite and retry limit.','Arabic content and QA tests pass.'),
('4','Human approval and publishing','Send approval links, handle approve/reject and publish approved content to Telegram.','One approved post publishes once; rejected posts do not publish.'),
('5','Leads and email','Score incoming leads, send welcome/follow-ups, handle unsubscribe and reply commands.','Email log, unsubscribe and reply tests pass.'),
('6','Reporting and client status','Aggregate seven-day activity, email client and agency, expose task status and previews.','Report metrics reconcile with Data Tables.'),
('7','Integration and regression','Run the complete route and test failures, duplicates and recipient behavior.','Test results and issue fixes recorded.'),
('8','Documentation and presentation','Freeze exports, finish handbook, rehearse demo and prepare infographic.','Handover files and live demo ready.')], [0.55,1.35,2.55,2.65])
h(d,'Dependencies and ownership')
bullets(d,[
'Shared foundation must be ready before the client intake and AI generation phases.',
'Content writing and QA must pass before human approval and publication are demonstrated.',
'The report and status page need Data Table rows from the preceding phases.',
'The project specification assigns five team members across the AGY workflows. Enter actual student names in the team roster; none are assumed here.'
])
h(d,'Milestone checklist')
table(d,['Milestone','Acceptance check'],[
('M1: Data and intake','Brief produces a saved client and traceable task.'),
('M2: Content and approval','Draft passes QA and reaches a human approval form.'),
('M3: Live channel','Approved item appears once in the Telegram channel.'),
('M4: Lead conversion','Known lead receives a welcome email; an explicit START reply produces one next-step email.'),
('M5: Reporting','Client and agency each receive the weekly report when distinct addresses are registered.'),
('M6: Handover','Workflow exports, tests, documentation and presentation asset are present.')])
para(d,'Source: PROJECT_SPEC.md (phases and roles), README.md and the existing workflow/test documentation. Dates and institutional deadlines were not supplied.')
save(d,'Project_Timeline.docx')

d=setup('Project Instructions & Common Q&A', TITLE + ' | Team handover and demonstration guide')
h(d,'Purpose and working rules')
para(d,'Use the existing local n8n deployment to demonstrate a small marketing agency. A client brief initiates content generation, quality review, human approval and publishing. A separate lead route handles prospective customers. Reporting and a client status view read the stored activity.')
bullets(d,[
'Use the existing n8n container and the AGY workflows. Do not create extra workflows for the demonstration.',
'Keep credentials inside n8n. Do not put API keys, email passwords or signed links in exported files.',
'Use synthetic client and lead information during the demonstration.',
'Require human approval before a post is published. The FAQ chat is automated and does not connect to a human agent.',
'Use http://localhost:5678 on the computer that runs n8n. Local approval and unsubscribe links will not open from a remote device without separate hosting.'
])
h(d,'How to run the demonstration')
numbered(d,[
'Start the existing Docker container and confirm the n8n editor responds at http://localhost:5678. Open the Arabic portal from client-portal/index.html.',
'Submit a sample client brief at /form/client-brief. Specify the exact subject, offer or product, audience, message and action requested.',
'Show the task, generated drafts and QA outcome in n8n Data Tables. Read the Telegram approval message and open its generated local form link.',
'Approve one suitable item. Show the resulting Telegram channel post and its Published status. Reject a different test item only if one is available.',
'Submit a synthetic prospective lead at /form/agency-lead-form. The client/account field accepts the brief email or its client ID; the lead email is a separate field.',
'Show the welcome email and email log. A reply with START or ابدأ requests the next step and stops automated follow-ups.',
'Open /form/agency-status-page with the registered brief email. Add the task ID to inspect content previews and published links.',
'Trigger the weekly report demonstration for a registered client, then check its saved report and the client and agency mailboxes.'
])
h(d,'Common Q&A')
qa=[
('What is a client brief?','A request from an existing or prospective service client. It defines the business, audience, goal, platform and exact content subject. A café was only an example; the form supports other industries.'),
('What is a lead?','A person or business that might buy Agency Flow services. The lead form collects their contact details and interest so the agency can follow up. It is distinct from a client content brief.'),
('Where does a client ID come from?','The intake workflow creates it when a brief is saved. The lead form can also identify the account by the email used in the brief, so a person does not need to memorize the ID.'),
('What should the lead write in the message?','The service need and the intended result. Example: “We need a monthly content plan for our Instagram account and would like to know the packages and price.”'),
('Why is human approval required?','Generated copy can be factually wrong or off-brand. AGY-03 waits for an explicit approve decision before publication.'),
('Which social channel publishes live?','Telegram is the demonstrated live publishing channel. Other platform references in the brief do not prove an external API publication.'),
('Does the chat reach a staff member?','No. The portal chat answers a fixed set of service questions. It does not save messages or open a human support ticket.'),
('What happens after a lead replies START?','AGY-04 matches the saved lead and reply reference, sends one getting-started message and stops the scheduled follow-ups. The email sending account must be connected for replies to be read.'),
('Why does an email include unsubscribe?','The link opts the lead out of further automated marketing follow-ups. It does not mean the person has purchased a subscription.'),
('Who receives a weekly report?','For a registered client, the client email from the brief and the configured agency mailbox receive separate copies. If both addresses are identical, only one email is sent. The synthetic CL-DEMO-001 example is agency-only.'),
('What does the status page show?','A registered email gives the client-level summary. A matching task ID adds content text, previews, approval states and published links when available.'),
('What if a workflow fails?','Inspect the failed execution in n8n, record the node and error, and check the AGY-99 Telegram alert. Never expose credential values in screenshots or notes.'),
('Can a remote examiner open localhost links?','No. Localhost refers to the examiner’s own computer. Run the demo on the n8n host or arrange approved public hosting beforehand.')]
for q,a in qa:
    h(d,q,2); para(d,a)
para(d,'Reference: README.md, client-portal/README.md, docs/architecture.md, docs/test-cases.md and current AGY workflow exports. Some older demo notes still mention port 5679; the current project README uses 5678.')
save(d,'Project_Instructions_and_QA.docx')

d=setup('Project Documentation', TITLE + ' | Implementation and handover')
h(d,'1. Executive summary')
para(d,'The project demonstrates a local, self-hosted marketing agency workflow. Clients submit structured content briefs through an Arabic portal. n8n stores the request, generates draft content through free-model routing, checks quality, asks a human to approve each item and publishes approved content to a Telegram channel. A separate agency lead form sends email follow-ups. The system also produces weekly reports and a client-facing status view.')
h(d,'2. Scope and users')
table(d,['User','What they do'],[
('Service visitor','Reads the portal and uses the fixed FAQ chat to learn about the service.'),
('Client','Submits a detailed brief, checks task status and receives reports.'),
('Prospective lead','Asks about Agency Flow services and receives follow-up email.'),
('Agency operator','Reviews Telegram approval requests, approves or rejects posts, monitors errors and receives reports.')])
h(d,'3. System architecture')
para(d,'The portal is static HTML, CSS and JavaScript. The existing Docker-hosted n8n instance runs forms, webhooks, schedules and orchestration. n8n Data Tables hold clients, tasks, content, leads, email events and reports. AGY-00 routes AI requests to zero-priced OpenRouter models and configured Groq/Gemini fallbacks. Telegram carries approvals, alerts and live channel posts. SMTP sends email; the connected Gmail account supports reply checks.')
table(d,['Component','Input','Output'],[
('Client portal','Browser interaction','Links to n8n forms and fixed FAQ responses.'),
('AGY-01 intake','Detailed client brief','Client row, task row and downstream content request.'),
('AGY-02 + AGY-05','Brief and generated drafts','Content rows, QA results and bounded rewrites.'),
('AGY-03 approval','QA-passed content','Approval form, decision and Telegram publication.'),
('AGY-04 leads','Lead form and email replies','Lead status, welcome/follow-up email and email log.'),
('AGY-06 + AGY-07','Saved Data Table rows','Weekly report email and client status page.'),
('AGY-99','Workflow failure','Operator alert.')])
h(d,'4. Data model')
table(d,['Table','Key relationship','Purpose'],[
('clients','client_id','Business profile and report recipient from the brief.'),
('tasks','task_id + client_id','Tracks the request and its current workflow state.'),
('content_calendar','content_id + task_id','Draft text, visual prompt/preview, QA, approval and published link.'),
('leads','lead_id + client_id','Prospect identity, score, reply and unsubscribe state.'),
('email_log','email_id + lead_id','Deduplicated sending and reply events.'),
('reports','report_id + client_id','Seven-day metrics, summary and send time.')])
h(d,'5. Main process')
numbered(d,[
'The client completes the detailed brief. Required data includes business identity, audience, goal, platform and the precise subject of the requested content.',
'AGY-01 validates and stores the request, then AGY-02 generates draft content through AGY-00.',
'AGY-05 checks each draft. Failed items get limited targeted rewrites; passing items reach AGY-03.',
'AGY-03 sends an approval link to the operator. Approval can publish to Telegram; rejection records feedback and avoids publication.',
'AGY-04 scores a separate prospective lead, sends a welcome email, handles follow-ups, unsubscribe and an explicit reply asking to start.',
'AGY-06 calculates weekly counts from Data Tables, saves the report and emails the client and agency. AGY-07 displays account and task status.'
])
h(d,'6. Technology and integrations')
table(d,['Technology','Role','Constraint'],[
('n8n Community in Docker','Automation runtime','Existing local container; do not delete its volume.'),
('HTML, CSS, JavaScript','Arabic portal','FAQ chat is rule-based.'),
('n8n Data Tables','Shared data store','Stable IDs join rows between workflows.'),
('OpenRouter, Groq, Gemini','AI text generation and QA','Gateway accepts only eligible free models and cleanly fails when unavailable.'),
('Telegram','Operator messages and live post destination','Human approval uses a local form URL.'),
('SMTP and Gmail','Outbound mail and reply detection','Credentials remain in n8n; receipt and inbox placement can differ.')])
h(d,'7. Validation and evidence')
para(d,'The repository includes test cases TC-01 through TC-20 and recorded results covering intake validation, Arabic content, banned words, fallback behavior, QA retries, approval, duplicate protection, lead email/unsubscribe/replies, report metrics, status lookup and an integration run. Later debugging also verified the client/agency report recipient split and a single getting-started email after a START reply. The test log is historical evidence; rerun a safe smoke test before presentation.')
h(d,'8. Deployment and demonstration')
bullets(d,[
'Existing n8n editor and forms use http://localhost:5678.',
'Portal source is client-portal/index.html and can be opened on the same machine.',
'Workflow exports are in workflows/. The test-only AGY-98 harness stays inactive.',
'Signed approval and unsubscribe URLs are generated per run and must not be copied into a handout.',
'The live social proof is the Telegram channel. Other platforms are outside the verified live publication path.'
])
h(d,'9. Known limitations and future work')
bullets(d,[
'Localhost links only work on the machine hosting n8n. Remote use requires a separately approved deployment.',
'The FAQ chat answers preset questions and cannot transfer a conversation to a human.',
'Email delivery is confirmed when SMTP accepts a send, but final inbox placement depends on the recipient provider.',
'Other social platforms are not live publication targets in this demonstration.',
'A later version could add authenticated remote client access, a human support inbox and verified platform integrations.'
])
h(d,'10. Handover files')
para(d,'README.md explains startup and routes. PROJECT_SPEC.md records the original build scope. docs/ contains architecture, data model, runbook, test cases and results. workflows/ contains exported AGY workflow JSON. scripts/ contains health, export, backup and deployment helpers. The academic pack in deliverables/ contains the timeline, instructions and Q&A, this handbook, a blank proposal template and a one-slide infographic.')
save(d,'Project_Documentation.docx')

d=setup('Project Proposal Template', 'Blank form for a project outside the proposed project list', team_mark=False)
para(d,'Complete this form and submit it to the lecturer for approval before starting an external project. This is a blank template; no project choice or approval is implied.')
table(d,['Field','Enter details'],[
('Course / programme','____________________________________________________________'),
('DEPI track','____________________________________________________________'),
('Project title','____________________________________________________________'),
('Team name / group number','____________________________________________________________'),
('Student names and IDs','____________________________________________________________'),
('Lecturer / supervisor','____________________________________________________________'),
('Submission date','____________________________________________________________')], [2.3,4.6])
sections=[
('1. Project summary','State the project idea in 100-150 words.'),
('2. Problem and motivation','Who has the problem, and what evidence shows it matters?'),
('3. Target users and stakeholders','Identify the people who will use or approve the result.'),
('4. Proposed solution and scope','Describe the main functions and what the first version will include.'),
('5. Technology and data','List planned tools, data sources, integrations and privacy considerations.'),
('6. AI component, if applicable','Explain what AI does, how its output will be checked, and the fallback if it fails.'),
('7. Development plan','List phases, owners, estimated duration and key dependencies.'),
('8. Deliverables and success criteria','List the demonstrable artifacts and measurable acceptance tests.'),
('9. Risks and mitigation','Name the main technical, access, cost and schedule risks.'),
('10. References and related work','List any sources, prior systems or datasets used to justify the idea.')]
for title,prompt in sections:
    h(d,title,2); para(d,prompt)
    for _ in range(3 if title.startswith(('1.','2.','4.','7.')) else 2): para(d,'________________________________________________________________________________')
h(d,'Lecturer decision')
table(d,['Decision','Mark one'],[('Approved','[   ]'),('Approved with revisions','[   ]'),('Not approved','[   ]')])
para(d,'Comments: ___________________________________________________________________________')
para(d,'________________________________________________________________________________')
para(d,'Lecturer name: __________________________  Signature: ____________________  Date: ______________')
save(d,'Proposal_Template.docx')

# Single 16:9 editable slide. The track remains unfilled because the source does not name it.
prs=Presentation(); prs.slide_width=PI(13.333); prs.slide_height=PI(7.5)
slide=prs.slides.add_slide(prs.slide_layouts[6])
def box(x,y,w,ht,fill,line=None,rad=False):
    s=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rad else MSO_SHAPE.RECTANGLE,PI(x),PI(y),PI(w),PI(ht))
    s.fill.solid(); s.fill.fore_color.rgb=PC(*fill)
    s.line.fill.background() if line is None else None
    if line is not None: s.line.color.rgb=PC(*line)
    return s
def txt(x,y,w,ht,text,size=16,color=(25,47,91),bold=False):
    s=slide.shapes.add_textbox(PI(x),PI(y),PI(w),PI(ht)); tf=s.text_frame; tf.clear(); tf.word_wrap=True
    p=tf.paragraphs[0]; p.text=text; p.font.name='Arial'; p.font.size=PP(size); p.font.bold=bold; p.font.color.rgb=PC(*color)
    return s
box(0,0,13.333,7.5,(247,249,253))
box(.35,.25,1.1,.46,(25,47,91),rad=True); txt(.54,.32,.75,.25,'DEPI',16,(255,255,255),True)
txt(1.62,.31,5,.25,'Digital Egypt Pioneers Initiative',12,(74,91,123))
txt(9.8,.31,3.2,.27,'Track: [enter DEPI track]',11,(103,112,130))
txt(.5,.94,12.4,.5,TITLE,29,(25,47,91),True)
txt(.5,1.51,12.3,.37,'From a detailed brief to approved content, lead follow-up and weekly reporting',16,(74,91,123))
stages=[('01','Client brief','Detailed subject\nAudience + goal'),('02','AI content','Drafts\nFree-model gateway'),('03','Quality check','Review\nTargeted rewrite'),('04','Human approval','Approve / reject\nTelegram post'),('05','Agency results','Leads + email\nWeekly report')]
for i,(num,head,body) in enumerate(stages):
    x=.5+i*2.56
    box(x,2.35,2.32,2.06,(255,255,255),(226,232,242),True)
    box(x+.16,2.53,.53,.46,[(25,47,91),(94,65,159),(0,134,174),(224,125,48),(36,137,100)][i],rad=True)
    txt(x+.27,2.61,.36,.22,num,12,(255,255,255),True)
    txt(x+.16,3.12,2.04,.35,head,17,(25,47,91),True)
    txt(x+.16,3.55,2.04,.68,body,13,(75,91,112))
    if i<4:
        line=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,PI(x+2.32),PI(3.36),PI(x+2.55),PI(3.36))
        line.line.color.rgb=PC(0,154,189); line.line.width=PP(2)
txt(.5,4.83,4.2,.32,'Actual system',18,(25,47,91),True)
txt(.5,5.25,12.25,.5,'Arabic portal  →  n8n workflows  →  Data Tables  →  Telegram / SMTP',18,(25,47,91),True)
box(.5,5.94,12.3,.88,(232,238,249),rad=True)
txt(.75,6.1,11.9,.25,'Outputs: approved Telegram posts   •   lead email trail   •   client and agency reports   •   task status',14,(25,47,91),True)
txt(.5,7.17,12.2,.2,'Source: project specification, workflow exports and README. Track name to be supplied by the team.',8,(105,115,135))
prs.save(OUT/'Project_Infographic.pptx'); print(OUT/'Project_Infographic.pptx')

# High-resolution preview from the same slide copy and geometry.
W,H=2560,1440; scale=W/13.333
im=Image.new('RGB',(W,H),'#f7f9fd'); dr=ImageDraw.Draw(im)
font_dir=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
def font(sz,b=False): return ImageFont.truetype(str(font_dir/('arialbd.ttf' if b else 'arial.ttf')),int(sz*scale/72))
def pt(x,y): return (int(x*scale),int(y*scale))
def text_img(x,y,s,size,c,b=False): dr.text(pt(x,y),s,font=font(size,b),fill=c)
dr.rounded_rectangle((*pt(.35,.25),*pt(1.45,.71)),radius=10,fill='#192f5b')
text_img(.53,.29,'DEPI',16,'white',True)
text_img(1.62,.34,'Digital Egypt Pioneers Initiative',12,'#4a5b7b')
text_img(9.85,.34,'Track: [enter DEPI track]',11,'#677082')
text_img(.5,.93,TITLE,29,'#192f5b',True)
text_img(.5,1.51,'From a detailed brief to approved content, lead follow-up and weekly reporting',16,'#4a5b7b')
cols=['#192f5b','#5e419f','#0086ae','#e07d30','#248964']
for i,(num,head,body) in enumerate(stages):
    x=.5+i*2.56
    dr.rounded_rectangle((*pt(x,2.35),*pt(x+2.32,4.41)),radius=20,fill='white',outline='#e2e8f2',width=3)
    dr.rounded_rectangle((*pt(x+.16,2.53),*pt(x+.69,2.99)),radius=13,fill=cols[i])
    text_img(x+.27,2.62,num,12,'white',True)
    text_img(x+.16,3.13,head,17,'#192f5b',True)
    for j,line in enumerate(body.split('\n')): text_img(x+.16,3.56+j*.31,line,13,'#4b5b70')
    if i<4: dr.line((*pt(x+2.32,3.36),*pt(x+2.55,3.36)),fill='#009abd',width=5)
text_img(.5,4.83,'Actual system',18,'#192f5b',True)
text_img(.5,5.25,'Arabic portal  >  n8n workflows  >  Data Tables  >  Telegram / SMTP',18,'#192f5b',True)
dr.rounded_rectangle((*pt(.5,5.94),*pt(12.8,6.82)),radius=20,fill='#e8eef9')
text_img(.75,6.12,'Outputs: approved Telegram posts   |   lead email trail   |   reports   |   task status',14,'#192f5b',True)
text_img(.5,7.18,'Source: project specification, workflow exports and README. Track name to be supplied by the team.',8,'#697387')
im.save(OUT/'Project_Infographic.png'); print(OUT/'Project_Infographic.png')
