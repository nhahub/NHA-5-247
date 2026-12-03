"""Render a diagnostic contact sheet from editable PPTX shapes without Office UI."""
from pathlib import Path
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'deliverables'/'Agency_Flow_Project_Presentation.pptx'
DEST=ROOT/'deliverables'/'Agency_Flow_Presentation_Contact_Sheet.png'
P=Presentation(SOURCE)
SW,SH=P.slide_width,P.slide_height
W,H=1280,720
FONT_DIR=Path('C:/Windows/Fonts')

def px(v,axis='x'): return round(v/(SW if axis=='x' else SH)*(W if axis=='x' else H))
def col(obj,default='#ffffff'):
    try:
        v=obj.rgb
        return '#'+str(v) if v else default
    except Exception: return default
def font(pt,bold=False):
    path=FONT_DIR/('arialbd.ttf' if bold else 'arial.ttf')
    return ImageFont.truetype(str(path),max(9,round(pt*96/72)))
def wrap(draw,value,f,width):
    lines=[]
    for chunk in value.split('\n'):
        words=chunk.split(' '); current=''
        for word in words:
            candidate=(current+' '+word).strip()
            if current and draw.textlength(candidate,font=f)>width:
                lines.append(current); current=word
            else: current=candidate
        lines.append(current)
    return lines

thumbs=[]; problems=[]
for idx,slide in enumerate(P.slides,1):
    im=Image.new('RGB',(W,H),'#ffffff'); d=ImageDraw.Draw(im)
    for sh in slide.shapes:
        x,y,w,h=px(sh.left),px(sh.top,'y'),px(sh.width),px(sh.height,'y')
        if sh.shape_type==MSO_SHAPE_TYPE.LINE:
            try: lc=col(sh.line.color,'#cbd5e1')
            except Exception: lc='#cbd5e1'
            d.line((x,y,x+w,y+h),fill=lc,width=max(1,round(sh.line.width.pt*1.33) if sh.line.width else 1))
            continue
        if sh.shape_type==MSO_SHAPE_TYPE.AUTO_SHAPE:
            try: fill=col(sh.fill.fore_color,'#ffffff')
            except Exception: fill='#ffffff'
            try: outline=col(sh.line.color,None) if sh.line.fill.type else None
            except Exception: outline=None
            name=str(sh.auto_shape_type)
            if 'OVAL' in name: d.ellipse((x,y,x+w,y+h),fill=fill,outline=outline,width=2)
            elif 'ROUNDED' in name: d.rounded_rectangle((x,y,x+w,y+h),radius=16,fill=fill,outline=outline,width=2)
            else: d.rectangle((x,y,x+w,y+h),fill=fill,outline=outline,width=2)
        if not sh.has_text_frame: continue
        tf=sh.text_frame
        margin=px(tf.margin_left)
        tx=x+margin; tw=max(1,w-2*margin)
        rendered=[]
        for p in tf.paragraphs:
            if not p.text: continue
            r=p.runs[0] if p.runs else None
            pt=p.font.size.pt if p.font.size else (r.font.size.pt if r and r.font.size else 16)
            bold=bool(p.font.bold) if p.font.bold is not None else (bool(r.font.bold) if r else False)
            f=font(pt,bold)
            color=col(p.font.color, col(r.font.color,'#142b4d') if r else '#142b4d')
            for a in wrap(d,p.text,f,tw): rendered.append((a,f,color,round(pt*96/72*1.12)))
        total=sum(z[3] for z in rendered)
        if total>h+5: problems.append(f'slide {idx}: text may exceed box: {sh.text[:60]!r} ({total}px > {h}px)')
        ty=y+max(0,(h-total)//2)
        for a,f,c,step in rendered:
            d.text((tx,ty),a,font=f,fill=c)
            ty+=step
    thumbs.append(im.resize((640,360)))

sheet=Image.new('RGB',(1280,((len(thumbs)+1)//2)*360),'#e7edf5')
for i,im in enumerate(thumbs):
    sheet.paste(im,((i%2)*640,(i//2)*360))
sheet.save(DEST)
print(DEST)
print('slides',len(thumbs))
print('possible overflow',len(problems))
for p in problems: print(p)
