"""Expanded presentation with the same visual system as the original studio deck."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor as RGB
from PIL import Image, ImageDraw, ImageFont, ImageOps
from io import BytesIO
import sys

r=Presentation();r.slide_width=Pt(960);r.slide_height=Pt(540)
art=Image.open(sys.argv[1]);W,H=art.size
pages=[]
def page(label,note,src='',dark=False):
 global s,im,d,fg,ac,bg
 bg,fg,ac=('103D3C','FFF6E8','FFB37D') if dark else ('FAF4E9','103D3C','A33F21')
 s=r.slides.add_slide(r.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=RGB.from_string(bg)
 im=Image.new('RGB',(960,540),'#'+bg);pages.append(im);d=ImageDraw.Draw(im)
 s.notes_slide.notes_text_frame.text=note+('\n\nSources\n'+src if src else '')
 t(44,30,'AGENCY FLOW     /     '+label.upper(),12,1,ac)
 t(44,499,f'{len(pages):02}     /     16',11,1,ac)
def t(x,y,v,z=18,b=0,c=None,w=None):
 c=c or fg;w=w or 930-x
 f=ImageFont.truetype('C:/Windows/Fonts/'+('georgia.ttf' if b==2 else 'arialbd.ttf' if b else 'arial.ttf'),z)
 for l in v.split('|'):
  if f.getlength(l)>w: print('WIDTH',len(pages),l,round(f.getlength(l)),w)
  a=s.shapes.add_textbox(Pt(x),Pt(y),Pt(w),Pt(z*1.3)).text_frame;a.word_wrap=False;a.margin_left=a.margin_top=a.margin_bottom=a.margin_right=0
  p=a.paragraphs[0];p.text=l;p.font.name='Georgia' if b==2 else 'Arial';p.font.bold=b==1;p.font.size=Pt(z);p.font.color.rgb=RGB.from_string(c)
  d.text((x,y+z*.12),l,font=f,fill='#'+c);y+=round(z*1.24)
def pic(i,x=540,y=0,w=420,h=540):
 a=i%2*W//2;b=i//2*H//2
 u=ImageOps.fit(art.crop((a+10,b+10,a+W//2-10,b+H//2-10)),(2*w,2*h))
 buf=BytesIO();u.save(buf,'PNG');s.shapes.add_picture(buf,Pt(x),Pt(y),Pt(w),Pt(h));im.paste(u.resize((w,h)),(x,y))
def title(v):t(44,77,v,35,2)
def block(x,y,k,v,w=435):
 t(x,y,k,14,1,ac,w);t(x,y+27,v,18,0,fg,w)

page('The project','Agency Flow connects a client brief to published content and a weekly report. A separate lead path helps sell the agency service. The pottery campaign is a fictional teaching example and the artwork was generated for this deck.',dark=True)
pic(0,520,0,440,540)
t(44,125,'Agency Flow',65,2,w=465)
t(44,226,'A marketing request, carried from|first question to visible result.',24)
t(44,376,'Client intake    Content & visual creation|Human approval    Leads    Reporting',17,1)
t(44,459,'Graduation project  /  four-person team',14,0,ac)

page('Where the work begins','There are three entry points. The service visitor can read fixed FAQ answers. A client submits a detailed campaign brief. A prospective buyer of agency services submits a lead form. The latter two are separate processes.','client-portal/README.md, AGY-01, AGY-04')
title('Three entry points, two working paths')
block(44,155,'01   SERVICE QUESTION','A visitor reads the portal FAQ before|deciding whether to contact the agency.',425)
block(44,260,'02   CLIENT CONTENT BRIEF','A client specifies a campaign. This starts|content creation and approval.',425)
block(44,365,'03   AGENCY LEAD','A prospect asks about Agency Flow services.|This starts the email follow-up path.',425)
t(536,167,'CONTENT PATH',17,1,ac)
t(536,202,'Brief > Draft > QA > Visual|> Approval > Publication',21,2)
t(536,345,'LEAD PATH',17,1,ac)
t(536,380,'Inquiry > Welcome > Reply|or follow-up',21,2)

page('A precise client brief','The fictional studio wants a beginner pottery class promoted. The current brief form asks what the post is specifically about, the central message, offer details, timing and audience action. These details are saved with the request.','AGY-01 and client-portal/README.md')
pic(2)
title('The brief removes the guesswork')
t(44,170,'Illustrative request  /  pottery studio',17,1,ac)
block(44,214,'SUBJECT & AUDIENCE','First class for beginners.|People interested in hands-on crafts.')
block(44,315,'MESSAGE & FACTS','Make a small bowl by hand. Include|the actual price and date if provided.')
block(44,416,'ACTION','Ask readers to message the studio|to reserve a place.')

page('Intake and tracking','AGY-01 validates required fields, upserts the client by email and creates a new task for each valid request. The task ID connects later content, approval and status records. Invalid requests stop before table writes.','AGY-01 and docs/test-results.md, TC-01 to TC-03',True)
title('Every valid brief becomes a task')
block(44,164,'VALIDATE','Check the email, chosen platforms|and required campaign details.',410)
block(44,277,'SAVE CLIENT','Update the matching client account.|Keep its contact email for reports.',410)
block(44,390,'CREATE TASK','Assign a task ID and start the writer|and quality review.',410)
t(545,180,'CLIENT ID',17,1,ac);t(545,214,'Who requested the work',22,2)
t(545,311,'TASK ID',17,1,ac);t(545,345,'Which request to track',22,2)

page('AI model gateway','AGY-00 checks OpenRouter model prices at runtime and permits zero-priced :free models. Configured Groq and Gemini providers are fallbacks. If an eligible provider cannot respond, the step fails visibly. No paid model is selected.','AGY-00 and README.md')
title('One controlled route to AI')
block(44,167,'MODEL SELECTION','Check an OpenRouter :free model and|both published token prices before use.')
block(44,280,'FALLBACK','Try the configured Groq and Gemini|connections if the first model fails.')
block(44,393,'OUTPUT CONTRACT','Return structured content or a clear error|to the calling workflow.')
t(545,176,'WRITER',22,2);t(545,212,'Uses one content package request.',18)
t(545,298,'QA',22,2);t(545,334,'Reviews the generated batch.',18)
t(545,420,'REPORT',22,2);t(545,456,'Summarizes saved activity.',18)

page('Content writer   /   Omar Nasser','AGY-02 receives the client brief and creates content items in the calendar table. It produces copy for the chosen platforms, an ad and a blog item, plus hashtags, search terms and visual ideas as applicable. The quote is an illustrative example, not a live system output.','AGY-02 and docs/workflows.md')
title('One brief becomes usable drafts')
t(44,159,'“Shape your first bowl|by hand. Message us|to reserve a place.”',31,2,fg,445)
t(44,335,'ILLUSTRATIVE POST COPY',14,1,ac)
block(512,168,'INPUT','Subject, audience, tone, offer facts|and requested action.',410)
block(512,282,'OUTPUT','Platform posts, ad and blog copy.|Drafts are saved with the task ID.',410)
block(512,397,'NEXT','The QA workflow checks each item|before approval can begin.',410)

page('Quality assurance   /   Andrew Aziz','AGY-05 checks the saved drafts for completion, tone and forbidden words. Only failed items are returned to the writer. The retry limit is two rounds. Passed items continue to the approval workflow.','AGY-05, AGY-05b and docs/test-results.md, TC-04, TC-05, TC-08',True)
title('Only checked content moves forward')
block(44,165,'CHECK EACH DRAFT','Look for missing content, wrong tone|and banned wording.',425)
block(44,280,'IF IT FAILS','Save QA notes. Rewrite that item only.|Stop after the configured limit.',425)
block(44,395,'IF IT PASSES','Mark it QA_Passed and hand it to|the approval and visual workflow.',425)
t(543,177,'DRAFT',24,2);t(543,225,'↓   QA CHECK',21,1,ac)
t(543,296,'PASS  →  APPROVAL',20,1)
t(543,363,'FAIL  →  REWRITE',20,1)
t(543,432,'Still failing  →  alert the team',16)

page('Visual creator   /   Mustafa Othman','AGY-03 reads the approved text and client industry. AGY-00 attempts an English photo description. A defined industry fallback is used when the generated prompt is unusable. Pollinations receives the prompt and returns a 1024 by 1024 visual URL. The artwork here illustrates that process.','AGY-03, Build Visual Prompt Request and Build Image URL',True)
title('The image follows the post')
pic(1,535,65,380,380)
block(44,167,'READ THE CONTEXT','The post is about a handmade bowl.|The image should show that subject.')
block(44,278,'WRITE A PHOTO PROMPT','Describe the bowl, setting and light.|Exclude text, logos and watermarks.')
block(44,389,'GENERATE A PREVIEW','Build a 1024 × 1024 image URL.|Send the preview for human review.')
t(535,461,'AI illustration for this presentation',13,0,ac)

page('Human approval and publishing','AGY-03 changes a passing item to Pending_Approval and sends the operator a local form link with copy and visual preview. Approval claims the item once, posts it to Telegram and stores the URL. Rejection saves feedback and requests a rewrite.','AGY-03 and docs/test-results.md, TC-09 to TC-11')
pic(3,595,0,365,540)
title('A person decides what goes live')
block(44,172,'REVIEW','Check the caption, image and link|in the Telegram approval message.',520)
block(44,288,'APPROVE','Publish to the Telegram channel once.|Save the post URL and Published state.',520)
block(44,404,'REJECT','Keep it unpublished. Save feedback|and request one targeted rewrite.',520)

page('Lead capture   /   Sama Gomail','A prospective buyer asks about Agency Flow services on the separate lead form. AGY-04 identifies the associated account by brief email or client ID, scores interest, saves a lead row and sends a personalized welcome email. The sender email belongs to the lead, not the client account.','AGY-04 and client-portal/README.md')
title('A service inquiry starts a sales conversation')
t(44,157,'“Can you help us plan|next month’s content?”',29,2)
t(44,274,'The prospect shares their name, email|and service need. The workflow scores|the inquiry and saves a lead ID.',18)
block(512,164,'WELCOME MESSAGE','Introduces Agency Flow and invites|the person to describe what they need.',410)
block(512,300,'AGENCY VISIBILITY','A hot lead can trigger an agency|Telegram notification.',410)
t(44,431,'A client content brief and an agency lead have different purposes.',16,1,ac)

page('Email replies and follow-ups','AGY-04 records sent messages and checks whether the lead has replied or unsubscribed before each scheduled follow-up. Gmail checks the sender against a known lead. An explicit START or ابدأ triggers one next-step email.','AGY-04 and verified START reply handling')
title('The email path changes when the lead responds')
block(44,161,'NO REPLY','Send up to two follow-ups after|checking eligibility again.',425)
block(44,279,'REPLY WITH START / ابدأ','Send one getting-started email and|stop the scheduled messages.',425)
block(44,397,'OTHER REPLY OR UNSUBSCRIBE','Stop automated follow-ups.|Keep the email log traceable.',425)
t(547,173,'WELCOME',22,2);t(547,211,'↓',25,1,ac)
t(547,256,'REPLY CHECK',22,2);t(547,306,'↓',25,1,ac)
t(547,351,'NEXT STEP OR STOP',20,1)

page('Shared data and client status','Six n8n Data Tables store clients, tasks, content, leads, email events and reports. IDs connect each client to their work. AGY-07 checks the registered brief email. A task ID adds the post text, preview, approval state and published link when present.','docs/data-model.md and AGY-07',True)
title('The records make the work visible')
for y,k,v in [(157,'CLIENTS + TASKS','Who requested the campaign and which task runs.'),(232,'CONTENT CALENDAR','Drafts, QA notes, preview and published URL.'),(307,'LEADS + EMAIL LOG','Prospect status and each email event.'),(382,'REPORTS','Seven-day metrics and delivery record.')]:
 t(44,y,k,16,1,ac);t(355,y,v,18)
t(44,460,'Status lookup  /  brief email + optional task ID',16,1,ac)

page('Weekly report   /   Andrew Aziz','AGY-06 reads the preceding seven days from the shared tables, calculates metrics, saves the report and emails a copy to the registered client and the agency. The displayed counts come from a historical test client and are not the pottery example.','AGY-06 and docs/test-results.md, TC-16')
title('The client receives a measurable outcome')
t(44,145,'Verified test window ending 13 November 2026',16,1,ac)
for x,v,k in [(44,'9','Items created'),(337,'1','Published post'),(670,'4','Emails sent')]:
 t(x,199,v,75,2);t(x,300,k,17,1)
block(44,389,'CLIENT COPY','Sent to the email saved in the brief.')
block(506,389,'AGENCY COPY','Sent separately to the configured agency email.')
t(44,469,'Matching addresses receive one copy.',14,0,ac)

page('Reliability and validation','AGY-99 alerts the agency when a workflow fails and can mark the related task failed. The project has twenty documented test cases. The approval duplicate and report counting examples show specific fixes. Localhost approval links work on the host computer and Telegram is the verified live publishing channel.','AGY-99, docs/test-cases.md, docs/test-results.md',True)
title('20 tests cover success and failure')
block(44,156,'DUPLICATE APPROVAL','Submitting the same approval twice|published one Telegram post.',425)
block(44,276,'QA RETRY LIMIT','A failing item remained blocked after|two rewrites. Other items passed.',425)
block(44,396,'REPORT COUNTS','We corrected duplicated table reads.|The saved metrics then matched the rows.',425)
t(545,160,'IF A RUN FAILS',18,1,ac)
t(545,199,'AGY-99 sends a Telegram alert|and records the task error.',21,2)
t(545,367,'LIVE DEMO LIMIT',18,1,ac)
t(545,407,'Local links need the n8n host.|Live social publishing uses Telegram.',17)

page('Team and conclusion','Close by showing a prepared task: brief, draft, quality result, visual preview, approval, published link, lead email, status page and weekly report. Team roles were confirmed by the user.',dark=True)
title('One request. A result the client can see.')
t(44,149,'Mustafa Othman',25,2);t(430,153,'Visual Creator & Team Leader',20,1,ac)
t(44,217,'Omar Nasser',25,2);t(430,221,'Content Writer',20,1,ac)
t(44,285,'Sama Gomail',25,2);t(430,289,'Email Marketing',20,1,ac)
t(44,353,'Andrew Aziz',25,2);t(430,357,'Analytics & Quality Assurance',20,1,ac)
t(44,446,'Demo route  /  brief → content → image → approval → report',17,1,ac)

page('Live demonstration','Start with a prepared fictional client brief. Show the saved task and content row, the quality result, visual prompt and preview, then the approval decision and Telegram link. Open the separate lead journey, and finish with status and report outputs.','README.md and docs/demo-script.md')
title('Follow the record from start to finish')
for y,k,v in [(154,'01   BRIEF','Submit the campaign and save a task ID.'),(221,'02   CONTENT','Show the drafts, QA decision and visual preview.'),(288,'03   HUMAN REVIEW','Approve one item and open its Telegram post.'),(355,'04   CLIENT VIEW','Look up the task, then open the weekly report.'),(422,'05   LEAD PATH','Show a separate inquiry and its email log.')]:
 t(44,y,k,17,1,ac);t(305,y,v,19)

path=Path('deliverables/Agency_Flow_Studio')
r.save(str(path)+'.pptx')
sheet=Image.new('RGB',(960,2160))
for i,p in enumerate(pages):sheet.paste(p.resize((480,270)),(i%2*480,i//2*270))
sheet.save(str(path)+'.png')
assert len(Presentation(str(path)+'.pptx').slides)==16
