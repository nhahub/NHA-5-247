from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor as RGB
from PIL import Image,ImageDraw,ImageFont,ImageOps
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
 t(44,32,'AGENCY FLOW     /     '+label.upper(),12,1,ac)
 t(44,498,f'{len(pages):02}     /     10',11,1,ac)
def t(x,y,v,z=18,b=0,c=None,w=None):
 c=c or fg;w=w or 930-x
 f=ImageFont.truetype('C:/Windows/Fonts/'+('georgia.ttf' if b==2 else 'arialbd.ttf' if b else 'arial.ttf'),z)
 for l in v.split('|'):
  if f.getlength(l)>w: print(len(pages),l,round(f.getlength(l)),w)
  a=s.shapes.add_textbox(Pt(x),Pt(y),Pt(w),Pt(z*1.3)).text_frame;a.word_wrap=False;a.margin_left=a.margin_top=a.margin_bottom=a.margin_right=0
  p=a.paragraphs[0];p.text=l;p.font.name='Georgia' if b==2 else 'Arial';p.font.bold=b==1;p.font.size=Pt(z);p.font.color.rgb=RGB.from_string(c)
  d.text((x,y+z*.12),l,font=f,fill='#'+c);y+=round(z*1.24)
def pic(i,x=540,y=0,w=420,h=540):
 a=i%2*W//2;b=i//2*H//2
 u=ImageOps.fit(art.crop((a+10,b+10,a+W//2-10,b+H//2-10)),(2*w,2*h))
 buf=BytesIO();u.save(buf,'PNG');s.shapes.add_picture(buf,Pt(x),Pt(y),Pt(w),Pt(h));im.paste(u.resize((w,h)),(x,y))
def title(v):t(44,78,v,36,2)
def block(x,y,k,v,w=435):
 t(x,y,k,15,1,ac,w);t(x,y+30,v,18,0,fg,w)
page('Graduation project','Ask who decides when a draft is ready to publish. Follow one fictional studio through the process. The artwork illustrates the example.',dark=True)
pic(0,520,0,440,540);t(44,128,'Agency Flow',66,2,w=475)
t(44,230,'AI-assisted content creation|and email marketing',24)
t(44,376,'Mustafa Othman      Sama Gomail|Omar Nasser             Andrew Aziz',17,1)
page('Illustrative campaign','The Arabic portal offers preset FAQ answers before a client opens the brief. This fictional workshop demonstrates why specific facts matter.','client-portal/README.md and AGY-01')
pic(2);title('What should the|studio promote?')
t(44,202,'“Post about our studio” leaves the writer|guessing. The brief gives a clearer direction.')
block(44,290,'THE OFFER','A first pottery class for beginners.|Each participant shapes a small bowl.')
block(44,395,'THE ACTION','Ask readers to message the studio|to reserve a place.')
page('Content writing and quality checks','Omar’s writer produces captions, blog text and ad copy. Andrew’s checks flag failed items for up to two rewrite rounds. The caption here is illustrative.','AGY-02, AGY-05 and AGY-05b')
title('The brief gives the writer a concrete promise')
t(44,175,'“Shape your first bowl|by hand. Message us|to book a place in our|beginner class.”',32,2,fg,450)
t(44,394,'ILLUSTRATIVE TELEGRAM CAPTION',12,1,ac)
block(515,177,'OMAR NASSER   /   CONTENT WRITER','The writer uses the audience, offer|and requested action to draft copy.',400)
block(515,319,'ANDREW AZIZ   /   QA','Checks cover tone, missing details|and banned words. Only failed items|go back for revision, up to twice.',400)
page('Visual creator   /   Mustafa Othman','A model writes an English scene description from the post and business context. If the prompt is unusable, an industry preset supplies a fallback. A generic fallback makes human review especially important. The photo was generated for this presentation.','AGY-03 visual prompt and image URL nodes',True)
title('From caption to image')
pic(1,535,65,380,380)
block(44,163,'01   Choose the subject','The post is about making a bowl. The|visual should show what students make.')
block(44,270,'02   Describe the scene','A teal clay bowl on a workbench, lit|from the side. No lettering or logos.')
block(44,377,'03   Build the preview','The workflow requests a 1024 × 1024|image from Pollinations using FLUX.')
t(535,461,'AI illustration created for this example',13,0,ac)
page('Approval and publishing','Open the local review form from Telegram. The operator checks the caption and preview together. Rejection leaves the item unpublished.','AGY-03 and docs/test-results.md, TC-09 to TC-11')
pic(3,595,0,365,540);title('Does the image match|the class?')
t(44,193,'The reviewer checks the caption and preview.|A wheel would misrepresent a class taught by hand.')
block(44,288,'APPROVE','Publish once to Telegram and save the post link.',520)
block(44,383,'REJECT','Keep the post unpublished. Save the reviewer’s|feedback and request a rewrite.',520)
page('Email marketing   /   Sama Gomail','This is an independent sales conversation. The prospect wants agency services. A student booking a workshop is not automatically enrolled. Gmail checks the sender and lead reference.','AGY-04')
title('When a prospect replies, reminders stop')
t(44,162,'“Can you help us plan|next month’s posts?”',30,2)
t(44,282,'A business owner asks about Agency Flow.|The agency scores the inquiry and sends|a personalized welcome email.')
block(511,155,'START OR ابدأ','Send one email explaining the next step.|Stop scheduled reminders.',410)
block(511,264,'OTHER REPLY OR OPT-OUT','Stop automated follow-ups.',410)
block(511,354,'NO REPLY','Check eligibility again before each|of two possible reminders.',410)
page('System architecture','n8n runs in Docker. Content and leads enter through separate forms. Shared client IDs connect both paths to reports. The gateway checks OpenRouter pricing and uses configured Groq or Gemini fallbacks.','Workflow exports, README.md and docs/data-model.md',True)
title('How n8n connects the work')
for y,k,v in [(163,'Client portal','Arabic service FAQ, campaign brief and lead form'),(230,'Content workflow','Writer and QA use an AI gateway. Telegram carries|the review link and publishes approved posts.'),(315,'Email workflow','SMTP sends outreach. Gmail checks for replies.'),(382,'Shared records','Six Data Tables link requests, posts and email events|to each client’s status page and weekly report.')]:
 t(44,y,k,20,1,ac);t(335,y,v,18)
page('Analytics   /   Andrew Aziz','These counts are from a historical test client, separate from the fictional campaign. The published post is included in approvals. SMTP acceptance does not guarantee inbox placement.','docs/test-results.md, TC-16 and execution 188. AGY-06 and AGY-07.')
title('Nine items created. One reached the channel.')
t(44,144,'One test client over seven days ending 13 November 2026',16,1,ac)
for x,v,k in [(44,'9','Items created'),(337,'1','Approved and published'),(670,'4','Emails sent')]:
 t(x,198,v,75,2);t(x,300,k,17,1)
block(44,380,'CLIENT STATUS','A brief email and task ID reveal the copy,|preview and published link.')
block(506,380,'WEEKLY REPORT','Client and agency get separate copies|unless they share an email address.')
page('Validation and limits','Twenty documented cases cover the project. These examples show observed behavior in specific tests. Local links and Telegram-only publication limit remote use.','docs/test-results.md, TC-08, TC-11 and TC-16')
title('What happened when we tested the controls?')
for y,k,v in [(157,'Repeated approval','Submitting the form twice produced one Telegram post.'),(238,'Failed quality check','After two rewrites, the failing item stayed blocked.|The other two items passed.'),(334,'Inflated report totals','Reading each table once removed duplicate counts.|The corrected report matched the source records.')]:
 t(44,y,k,19,1,ac);t(318,y,v,18)
t(44,450,'Live publishing is limited to Telegram. Approval links open on the n8n host.',16,1)
page('Project team','For the live demo, open a prepared task and compare its caption, preview and published link. Then show the lead reply log and the weekly report.',dark=True)
title('The team behind Agency Flow')
for y,k,v in [(160,'Mustafa Othman','Visual Creator & Team Leader'),(272,'Omar Nasser','Content Writer'),(342,'Sama Gomail','Email Marketing'),(412,'Andrew Aziz','Analytics & Quality Assurance')]:
 t(44,y,k,26,2);t(400,y+4,v,21,1,ac)
t(400,199,'Also built the portal, intake and publishing flows|and integrated the system.',16)
path='deliverables/Agency_Flow_Studio'
r.save(path+'.pptx')
sheet=Image.new('RGB',(960,1350))
for i,p in enumerate(pages):sheet.paste(p.resize((480,270)),(i%2*480,i//2*270))
sheet.save(path+'.png')
assert len(Presentation(path+'.pptx').slides)==10
