"""Create the presentation from the verified Agency Flow project files."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'deliverables' / 'Agency_Flow_Project_Presentation.pptx'
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

NAVY = (10, 22, 47)
DEEP = (18, 37, 73)
INK = (32, 48, 75)
MUTED = (92, 108, 133)
TEAL = (0, 190, 164)
CYAN = (0, 159, 210)
VIOLET = (119, 87, 220)
ORANGE = (240, 153, 72)
WHITE = (255, 255, 255)
PALE = (246, 249, 253)
LINE = (219, 228, 239)
SOFT_BLUE = (230, 240, 251)
SOFT_TEAL = (224, 247, 242)

def rgb(c): return RGBColor(*c)

def shape(slide, x, y, w, h, fill, radius=False, border=None, border_width=1):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                               Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if border:
        s.line.color.rgb = rgb(border); s.line.width = Pt(border_width)
    else: s.line.fill.background()
    if radius:
        try: s.adjustments[0] = .16
        except Exception: pass
    return s

def text(slide, x, y, w, h, value, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT,
         margin=0, font='Arial', spacing=1.05):
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = s.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    lines = value.split('\n')
    for i,line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line; p.alignment = align
        p.font.name = font; p.font.size = Pt(size); p.font.bold = bold; p.font.color.rgb = rgb(color)
        p.space_after = Pt(2); p.line_spacing = spacing
    return s

def line(slide, x1,y1,x2,y2,color=LINE,width=2):
    s=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    s.line.color.rgb=rgb(color); s.line.width=Pt(width)
    return s

def circle(slide,x,y,d,fill,border=None):
    s=slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    s.fill.solid(); s.fill.fore_color.rgb=rgb(fill)
    if border: s.line.color.rgb=rgb(border)
    else: s.line.fill.background()
    return s

def pill(slide,x,y,w,label,fill=SOFT_BLUE,color=DEEP,size=10):
    shape(slide,x,y,w,.34,fill,True)
    text(slide,x+.12,y+.04,w-.24,.26,label,size,color,True)

def base(section, n, dark=False):
    slide=prs.slides.add_slide(BLANK)
    shape(slide,0,0,13.333,7.5,NAVY if dark else PALE)
    text(slide,.55,.25,4.2,.25,'AGENCY FLOW  /  '+section.upper(),10,TEAL if dark else VIOLET,True)
    text(slide,12.23,.25,.55,.25,f'{n:02d}',11,(160,178,208) if dark else MUTED,True,PP_ALIGN.RIGHT)
    line(slide,.55,7.12,12.78,7.12,(58,79,111) if dark else LINE,1)
    text(slide,.55,7.17,7.4,.18,'AI CONTENT & MARKETING AUTOMATION AGENCY',8,(142,162,190) if dark else MUTED)
    return slide

def heading(slide, title, subtitle=None, dark=False):
    text(slide,.55,.69,12.2,.65,title,31,WHITE if dark else NAVY,True)
    if subtitle: text(slide,.57,1.39,11.9,.48,subtitle,15,(191,207,229) if dark else MUTED)

def card(slide,x,y,w,h,title,body,accent=TEAL,dark=False,eyebrow=None):
    shape(slide,x,y,w,h,(22,42,76) if dark else WHITE,True,(43,65,101) if dark else LINE)
    shape(slide,x+.2,y+.22,.08,.48,accent,True)
    if eyebrow: text(slide,x+.42,y+.18,w-.61,.28,eyebrow.upper(),10,accent,True)
    text(slide,x+.42,y+(.53 if eyebrow else .2),w-.61,.70 if eyebrow else .44,title,18,WHITE if dark else NAVY,True)
    text(slide,x+.42,y+(1.25 if eyebrow else .72),w-.61,h-(1.38 if eyebrow else .83),body,13,(194,208,227) if dark else MUTED)

def notes(slide, body):
    try: slide.notes_slide.notes_text_frame.text = body
    except Exception: pass

# 1 / Cover
s=base('Graduation project',1,True)
shape(s,8.4,0,4.93,7.1,DEEP)
for d,x,y,c in [(4.8,8.2,1.0,(32,63,105)),(3.45,9.0,1.68,(28,75,112)),(2.15,9.74,2.32,(26,103,130))]:
    circle(s,x,y,d,c)
for x,y,d,c in [(9.55,2.61,.8,TEAL),(10.85,3.42,.51,VIOLET),(8.92,4.5,.62,ORANGE),(11.58,5.01,.31,CYAN)]:
    circle(s,x,y,d,c)
line(s,9.95,3.02,11.1,3.65,WHITE,2)
line(s,9.95,3.02,9.2,4.76,WHITE,2)
line(s,11.1,3.65,11.75,5.17,WHITE,2)
pill(s,.65,1.18,2.6,'GRADUATION PROJECT',(35,65,103),WHITE,11)
text(s,.65,1.8,7.45,1.63,'AI Content &\nMarketing Automation',36,WHITE,True)
text(s,.65,3.57,7.2,.55,'One connected agency workflow, from brief to measurable delivery.',17,(197,216,235))
shape(s,.65,4.55,6.2,.04,TEAL)
text(s,.65,5.0,6.8,.35,'Presented by',12,TEAL,True)
text(s,.65,5.43,7.25,1.18,'Mustafa Othman  ·  Sama Gomail  ·  Omar Nasser\nAndrew Aziz',17,WHITE,True)
notes(s,'Introduce the project as a local n8n based agency workflow. The four provided names are used exactly as supplied. No DEPI track name was supplied.')

# 2 / Problem
s=base('Why this project',2)
heading(s,'A campaign gets stuck between disconnected steps','A small agency needs one clear route from a client request to an approved result.')
steps=[('01','Brief lacks detail','The team cannot tell which product, offer or message the post should cover.'),
       ('02','Content needs review','AI drafts still require checks for tone, facts and banned wording.'),
       ('03','Follow-up goes missing','Prospects and clients need different email paths and visible status.'),
       ('04','Results are hard to see','The client and agency need the same weekly view of delivered work.')]
for i,(num,t,b) in enumerate(steps):
    x=.55+i*3.15; card(s,x,2.2,2.94,3.55,t,b,[TEAL,CYAN,VIOLET,ORANGE][i],eyebrow=num)
shape(s,.55,6.06,12.23,.62,SOFT_BLUE,True)
text(s,.78,6.16,11.8,.37,'Design goal: keep content, leads, approvals and reporting traceable in one system.',16,DEEP,True)
notes(s,'These are the workflow problems addressed by the project, not measured market-wide statistics. Source: project specification and current project documentation.')

# 3 / Solution map
s=base('What we built',3,True)
heading(s,'Two journeys. One shared operating system.','Content production and lead conversion run as separate paths over shared n8n records.',True)
shape(s,.55,2.17,5.95,3.5,(22,42,76),True,(50,74,111))
pill(s,.81,2.43,1.85,'CLIENT CONTENT',(34,73,87),TEAL)
text(s,.82,2.95,5.4,.48,'Brief  →  Draft  →  QA',22,WHITE,True)
text(s,.82,3.59,5.4,.48,'Human approval  →  Telegram',19,(204,221,239))
text(s,.82,4.45,5.25,.68,'Detailed campaign context stays attached to the task and generated content.',14,(185,202,224))
shape(s,6.82,2.17,5.95,3.5,(22,42,76),True,(50,74,111))
pill(s,7.08,2.43,1.65,'AGENCY LEADS',(53,60,103),(186,162,255))
text(s,7.08,2.95,5.42,.48,'Lead  →  Welcome email',22,WHITE,True)
text(s,7.08,3.59,5.42,.48,'Reply / START  →  Next steps',19,(204,221,239))
text(s,7.08,4.45,5.22,.68,'Replies and unsubscribe stop the scheduled follow-up sequence.',14,(185,202,224))
shape(s,2.1,5.98,9.1,.63,(32,63,99),True)
text(s,2.5,6.13,8.3,.3,'SHARED DATA TABLES  ·  CLIENT STATUS  ·  WEEKLY REPORTS',15,WHITE,True,PP_ALIGN.CENTER)
notes(s,'The two paths are separate in the live project. The shared Data Tables connect client, task, content, lead, email and report records.')

# 4 / Architecture
s=base('Architecture',4)
heading(s,'A visual workflow with a small, explicit stack','The existing Docker-hosted n8n instance orchestrates all live paths.')
card(s,.55,2.08,2.45,3.3,'Arabic portal','Service FAQ, detailed brief, lead form and client status entry points.',TEAL)
card(s,3.3,2.08,3.0,3.3,'n8n orchestration','AGY workflows validate, route, wait for approval, send and report.',VIOLET)
card(s,6.62,2.08,2.45,3.3,'Data Tables','Clients, tasks, content, leads, email logs and reports.',CYAN)
card(s,9.39,2.08,3.39,3.3,'Connected services','Free AI models, Telegram publishing and SMTP email.',ORANGE)
for x1,x2 in [(3.0,3.3),(6.3,6.62),(9.07,9.39)]:
    line(s,x1,3.76,x2,3.76,CYAN,3)
shape(s,.55,5.79,12.23,.74,SOFT_TEAL,True)
text(s,.79,5.98,11.7,.32,'Guardrails: human approval · zero-price model check · credentials kept in n8n',15,DEEP,True)
notes(s,'Source: README.md, docs/architecture.md and workflow exports. Existing n8n uses localhost:5678. Telegram is the live social destination; other social platforms are not live API integrations.')

# 5 / Brief
s=base('Client intake',5)
heading(s,'The brief now answers “what exactly are we posting?”','The request captures the subject and the message before the writer starts.')
shape(s,.55,2.05,6.2,4.58,WHITE,True,LINE)
pill(s,.83,2.36,1.52,'CLIENT BRIEF',SOFT_TEAL,DEEP)
fields=[('01','Business & audience'),('02','Campaign subject'),('03','Product / offer details'),('04','Key message & differentiator'),('05','Dates, terms & call to action')]
for i,(num,label) in enumerate(fields):
    y=2.96+i*.64
    circle(s,.88,y,.34,SOFT_BLUE); text(s,.965,y+.055,.18,.22,num,9,DEEP,True)
    text(s,1.43,y-.01,4.9,.33,label,16,INK,True)
    if i<4: line(s,1.42,y+.52,6.35,y+.52,LINE,1)
shape(s,7.08,2.05,5.7,4.58,DEEP,True)
text(s,7.45,2.4,4.95,.36,'Why the added detail matters',18,TEAL,True)
text(s,7.45,3.02,4.95,1.12,'The writer receives a concrete topic, facts and intended action.',21,WHITE,True)
line(s,7.45,4.43,12.33,4.43,(74,102,140),1)
text(s,7.45,4.78,4.94,1.12,'The same context reaches QA, approval and any rewrite.',16,(200,218,237))
text(s,.56,6.67,8.2,.24,'OWNER  /  MUSTAFA OTHMAN  /  CLIENT INTAKE',10,VIOLET,True)
notes(s,'The brief applies across industries. A café was only an example used while defining the form. The actual workflow fields include subject, details, key message, offer, dates and call to action.')

# 6 / AI + QA
s=base('Content engine',6)
heading(s,'AI drafts are checked before anyone can publish','The gateway limits model choice; QA sends only failed items back for a bounded rewrite.')
for i,(title,body,col) in enumerate([
    ('AGY-00 / AI gateway','OpenRouter :free price check\nGroq and Gemini fallback',VIOLET),
    ('AGY-02 / Writer','One structured package\nCaptions, ad copy and prompts',CYAN),
    ('AGY-05 / QA','Tone, completeness and banned words\nTargeted rewrite on failure',TEAL)]):
    card(s,.55+i*4.13,2.12,3.86,3.46,title,body,col,eyebrow=f'STEP {i+1}')
    if i<2: line(s,4.41+i*4.13,3.87,4.67+i*4.13,3.87,CYAN,3)
shape(s,.55,5.91,12.23,.66,SOFT_BLUE,True)
text(s,.82,6.08,11.66,.3,'If no eligible free model responds, the run fails cleanly. No paid fallback is enabled.',14,DEEP,True)
text(s,.57,6.68,11.8,.23,'OWNERS  /  OMAR NASSER: CONTENT WRITER  /  ANDREW AZIZ: QA',10,VIOLET,True)
notes(s,'Explain the AI cost guardrail without claiming that free model availability is guaranteed. QA retries only failed items, within the configured limit. Source: AGY-00, AGY-02 and AGY-05 workflow exports and test results.')

# 7 / Approval
s=base('Human control',7,True)
heading(s,'A person makes the publish decision','Each QA-passed item pauses at a local approval form delivered through Telegram.',True)
card(s,.55,2.25,3.52,3.78,'Review request','The operator gets the copy, a visual preview when available, and a unique approval link.',CYAN,True,'01')
card(s,4.9,2.25,3.52,3.78,'Approve or reject','Approve claims the pending item. Reject stores feedback and requests a rewrite.',VIOLET,True,'02')
card(s,9.25,2.25,3.52,3.78,'Final state','An approved item publishes to the Telegram channel and stores the post URL.',TEAL,True,'03')
line(s,4.07,4.02,4.9,4.02,TEAL,3)
line(s,8.42,4.02,9.25,4.02,TEAL,3)
text(s,.57,6.46,11.4,.3,'A second submission cannot publish a content item that has already left the pending state.',13,(191,207,229))
text(s,.57,6.79,8.1,.2,'OWNER  /  MUSTAFA OTHMAN  /  APPROVAL & PUBLISHING',10,TEAL,True)
notes(s,'The current AGY-03 export has a visual prompt and Pollinations image URL path. Show a preview as available, but do not promise every external image loads. The approval form is local to the n8n host.')

# 8 / Leads
s=base('Lead conversion',8)
heading(s,'A lead is a prospect, not the client brief','AGY-04 captures interest in Agency Flow services and keeps the email conversation traceable.')
labels=[('Lead form','Contact + service need'),('Welcome','Personalized email'),('Reply START','One next-step email'),('Stop rules','Reply or unsubscribe')]
for i,(t,b) in enumerate(labels):
    x=.55+i*3.15
    shape(s,x,2.25,2.93,2.2,WHITE,True,LINE)
    circle(s,x+.2,2.48,.54,[TEAL,CYAN,VIOLET,ORANGE][i])
    text(s,x+.2,3.15,2.5,.35,t,19,NAVY,True)
    text(s,x+.2,3.64,2.52,.55,b,13,MUTED)
    if i<3: line(s,x+2.93,3.36,x+3.15,3.36,CYAN,3)
shape(s,.55,4.85,12.23,1.52,DEEP,True)
text(s,.86,5.13,4.2,.36,'Reply-aware automation',18,TEAL,True)
text(s,5.0,5.11,7.3,.82,'The saved lead and sender must match. A qualifying START reply triggers one getting-started message.',15,WHITE)
text(s,.57,6.67,8.1,.23,'OWNER  /  SAMA GOMAIL  /  EMAIL MARKETING',10,VIOLET,True)
notes(s,'This flow follows the live AGY-04 export and subsequent verified reply handling. The automated welcome invites a prospect to reply START or ابدأ. Unsubscribe stops later marketing follow-ups; it is not a purchase subscription.')

# 9 / Client view + reports
s=base('Client visibility',9)
heading(s,'Clients can see progress and receive the result','AGY-07 exposes task status; AGY-06 builds a seven-day report from saved activity.')
card(s,.55,2.16,5.94,3.55,'Client status','Registered brief email → account summary.\nEmail + task ID → content text, previews and published links.',CYAN)
card(s,6.82,2.16,5.96,3.55,'Weekly report','Created, approved and published counts; lead and email activity. Separate copies go to client and agency.',TEAL)
shape(s,.55,6.02,12.23,.59,SOFT_BLUE,True)
text(s,.82,6.14,11.66,.31,'Report example in test log: 9 posts created · 1 approved · 1 published · 4 emails sent',14,DEEP,True)
text(s,.57,6.69,8.5,.23,'OWNER  /  ANDREW AZIZ  /  ANALYTICS & QA',10,VIOLET,True)
notes(s,'The sample numbers are from the documented seven-day test window ending 13 November 2026 for one test client, not a claim about current production performance. A registered client and the agency each receive a report unless their addresses match.')

# 10 / Evidence
s=base('Evidence',10)
heading(s,'Built, exercised and documented','The repository records TC-01 through TC-20 across the working paths.')
proof=[('20','test cases','Intake, AI, QA, approval, leads, reporting and integration.'),
       ('1×','publication','Repeated approval form submission produced one channel post.'),
       ('2','report recipients','Client and agency copies verified for distinct addresses.'),
       ('1×','START response','The known lead received a single next-step email.')]
for i,(big,label,body) in enumerate(proof):
    x=.55+i*3.15
    shape(s,x,2.24,2.93,3.76,WHITE,True,LINE)
    text(s,x+.24,2.55,2.45,.83,big,41,[TEAL,CYAN,VIOLET,ORANGE][i],True)
    text(s,x+.24,3.55,2.45,.36,label.upper(),12,NAVY,True)
    line(s,x+.24,4.04,x+2.58,4.04,LINE,1)
    text(s,x+.24,4.3,2.44,1.28,body,13,MUTED)
text(s,.58,6.43,11.95,.29,'Sources: docs/test-results.md and the verified live fixes recorded in the project handover.',11,MUTED)
notes(s,'Test cases TC-01 through TC-20 are in docs/test-cases.md and recorded in docs/test-results.md. Later verified fixes include the client/agency recipient split and START reply deduplication. Do not present these as independent external audit results.')

# 11 / Team
s=base('The team',11,True)
heading(s,'Four people, one integrated project','Each member owns a clear part of the live workflow.',True)
shape(s,.55,2.1,5.52,3.96,(22,42,76),True,(50,74,111))
circle(s,.83,2.39,.72,TEAL)
text(s,1.05,2.56,.27,.25,'M',15,NAVY,True)
text(s,.83,3.35,4.88,.51,'Mustafa Othman',23,WHITE,True)
pill(s,.83,4.04,1.78,'TEAM LEADER',(33,73,88),TEAL)
text(s,.83,4.64,4.88,.9,'Client intake, approvals, publishing, portal and integration.',15,(197,215,235))
names=[('Sama Gomail','Email marketing & leads',6.42,2.1),('Omar Nasser','Content writer & AI',9.64,2.1),('Andrew Aziz','Analytics & QA',6.42,4.14)]
for name,role,x,y in names:
    shape(s,x,y,2.86,1.72,(22,42,76),True,(50,74,111))
    circle(s,x+.22,y+.28,.48,VIOLET if 'Sama' in name else CYAN if 'Omar' in name else ORANGE)
    text(s,x+.22,y+.88,2.38,.35,name,17,WHITE,True)
    text(s,x+.22,y+1.29,2.42,.25,role,11,(193,210,232))
shape(s,9.64,4.14,2.86,1.72,(28,55,86),True,(50,74,111))
text(s,9.91,4.45,2.31,1.0,'One shared system\nFour workstreams\nOne live demo',12,(207,221,239),True)
notes(s,'The team roles were confirmed directly by the user: Mustafa Othman is leader and handles the remaining work, Omar Nasser is content writer, Sama Gomail handles email marketing, and Andrew Aziz handles analytics and QA.')

# 12 / Close and demo
s=base('Demo & next steps',12,True)
heading(s,'Show the outcome, then explain the controls','A short live route demonstrates the full project without exposing credentials.',True)
left=[('01','Submit a detailed brief'),('02','Inspect draft + QA'),('03','Approve and show channel post')]
right=[('04','Capture a test lead'),('05','Show email and START response'),('06','Open status and report')]
for arr,x in [(left,.55),(right,6.72)]:
    for i,(n,label) in enumerate(arr):
        y=2.11+i*1.1
        shape(s,x,y,5.83,.88,(22,42,76),True,(51,75,111))
        circle(s,x+.2,y+.2,.49,TEAL if x<1 else VIOLET)
        text(s,x+.31,y+.31,.28,.2,n,10,NAVY if x<1 else WHITE,True)
        text(s,x+.85,y+.22,4.63,.43,label,17,WHITE,True)
shape(s,.55,5.78,12.0,.74,(31,65,88),True)
text(s,.9,5.96,11.2,.33,'Ready to demonstrate  ·  Human approval  ·  Traceable delivery  ·  Measurable reporting',15,WHITE,True,PP_ALIGN.CENTER)
notes(s,'Use fake lead data for the demo. Local links work on the n8n host. Future work: remote authenticated access, human chat handoff and verified additional social integrations. End with a live outcome rather than only a workflow diagram.')

OUT.parent.mkdir(exist_ok=True)
prs.save(OUT)
print(OUT)
print('slides',len(prs.slides))
