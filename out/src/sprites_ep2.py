import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'; A=S+'assets/'; F=S+'fonts/'
INK=(24,36,43); HAND=(52,75,113); RED=(0xB5,0x3A,0x3A); NAVY=(0x1C,0x20,0x27)
def f(n,s): return ImageFont.truetype(F+n,s)
def paper(W,H,seed=1,base=(0xD4,0xCD,0xBD)):
    rng=np.random.default_rng(seed)
    p=np.zeros((H,W,3),np.float32)+np.array(base,np.float32)
    p+=(cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),1.0)-0.5)[...,None]*16
    n2=cv2.resize(cv2.GaussianBlur(rng.random((H//8+1,W//8+1)).astype(np.float32),(0,0),3),(W,H))-0.5; p+=n2[...,None]*20
    yy,xx=np.mgrid[0:H,0:W]; p*=(1+0.05*(1-yy/H)-0.04*xx/W)[...,None]
    return Image.fromarray(np.dstack([np.clip(p,0,255),np.full((H,W),255)]).astype(np.uint8))
def stamp_on(d,box,txt,sz,col=RED,w=10):
    d.rounded_rectangle(box,radius=14,outline=col+(255,),width=w)
    d.text(((box[0]+box[2])/2,(box[1]+box[3])/2),txt,font=f('Cairo-800.ttf',sz),fill=col+(255,),anchor='mm')
# --- secret folder cover (closed)
W,H=1100,1400
cov=np.zeros((H,W,3),np.float32)+np.array(NAVY,np.float32)*1.25
rng=np.random.default_rng(4); cov+=(cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),1.2)-0.5)[...,None]*14
cv=Image.fromarray(np.dstack([np.clip(cov,0,255),np.full((H,W),255)]).astype(np.uint8)); d=ImageDraw.Draw(cv)
d.rectangle((40,40,W-40,H-40),outline=(120,125,135,255),width=3)
d.rounded_rectangle((W*0.18,H*0.32,W*0.82,H*0.62),radius=20,outline=RED+(255,),width=14)
d.text((W/2,H*0.41),'سري',font=f('Cairo-800.ttf',150),fill=RED,anchor='mm')
d.text((W/2,H*0.54),'الغرس الفكري',font=f('Cairo-800.ttf',96),fill=(0xEB,0xE6,0xD7),anchor='mm')
d.text((W/2,H*0.86),'ملف رقم ٢',font=f('Plex-700.ttf',50),fill=(150,155,165),anchor='mm')
cv.save(A+'ep2_folder.png')
# --- first page inside: الخطة المضادة
pg=paper(1040,1340,2); d=ImageDraw.Draw(pg)
d.text((520,170),'الخطة المضادة',font=f('Cairo-800.ttf',120),fill=INK,anchor='mm')
d.line((140,270,900,270),fill=INK,width=4)
for i in range(9):
    y=360+i*90; d.rounded_rectangle((150+(i%3)*60,y,900,y+18),8,fill=(170,165,155))
pg.save(A+'ep2_page.png')
# --- their page: كيف يستخدمونه ضدنا
pp=paper(900,640,3); d=ImageDraw.Draw(pp)
d.text((450,170),'كيف يستخدمونه',font=f('Cairo-800.ttf',92),fill=INK,anchor='mm')
d.text((450,360),'ضدنا',font=f('Cairo-800.ttf',150),fill=RED,anchor='mm')
for i in range(2): d.rounded_rectangle((130,480+i*55,770-i*120,500+i*55),8,fill=(170,165,155))
pp.save(A+'ep2_their.png')
# --- big plan sheet
pl=paper(2300,1900,5,base=(0xEB,0xE6,0xD7)); d=ImageDraw.Draw(pl)
for x in range(0,2300,100): d.line((x,0,x,1900),fill=(214,208,195),width=2)
for y in range(0,1900,100): d.line((0,y,2300,y),fill=(214,208,195),width=2)
d.text((2200,90),'الخطة',font=f('Cairo-800.ttf',90),fill=INK,anchor='ra')
pl.save(A+'ep2_plan.png')
# --- notes (handwritten on scraps)
def note(name,src,lines,w_t,rel,col=HAND,fn='ArefRuqaa-700.ttf'):
    s=Image.open(A+src+'.png').convert('RGBA'); sc=w_t/s.size[0]; s=s.resize((int(s.size[0]*sc),int(s.size[1]*sc)),Image.LANCZOS)
    lay=Image.new('RGBA',s.size,(0,0,0,0)); d=ImageDraw.Draw(lay); n=len(lines)
    for i,(t,c) in enumerate(lines):
        d.text((s.size[0]/2,s.size[1]*(i+1)/(n+1)),t,font=f(fn,int(s.size[1]*rel)),fill=c+(255,),anchor='mm')
    la=np.array(lay).astype(np.float32); sa=np.array(s).astype(np.float32); a=la[:,:,3:4]/255*0.93
    sa[:,:,:3]=sa[:,:,:3]*(1-a)+(la[:,:,:3]*sa[:,:,:3]/255)*a*0.35+la[:,:,:3]*a*0.65
    Image.fromarray(sa.astype(np.uint8)).save(A+name+'.png')
note('ep2_repeat','scrap1',[('التكرار = تأثير',INK)],760,0.34,fn='Cairo-800.ttf')
note('ep2_t1','scrap4',[('الوعي',HAND)],420,0.42)
note('ep2_t2','scrap5',[('المعرفة',HAND)],420,0.40)
note('ep2_t3','scrap8',[('الإيجابية',HAND)],440,0.36)
# four pillar cards: paper + Cairo title + hand subtitle
def card(name,title,sub,seed):
    c=paper(760,560,seed); d=ImageDraw.Draw(c)
    d.text((380,220),title,font=f('Cairo-800.ttf',112),fill=INK,anchor='mm')
    d.text((380,390),sub,font=f('ArefRuqaa-700.ttf',64),fill=HAND,anchor='mm')
    a=np.array(c); a[:,:,3]=255; Image.fromarray(a).save(A+name+'.png')
card('ep2_c1','قصص نجاح','أبناء وطننا',11)
card('ep2_c2','ترابطنا','مجتمع واحد',12)
card('ep2_c3','إنجازاتنا','نسلّط الضوء',13)
card('ep2_c4','ثقافتنا','نعرّف العالم',14)
hc=paper(880,560,15,base=(0xEB,0xE6,0xD7)); d=ImageDraw.Draw(hc)
d.rounded_rectangle((30,30,850,530),radius=18,outline=RED+(255,),width=12)
d.text((440,280),'هويتنا',font=f('Cairo-800.ttf',190),fill=RED,anchor='mm'); hc.save(A+'ep2_identity.png')
# stamps
def stamp(name,txt,w):
    fn=f('Cairo-800.ttf',120); b=fn.getbbox(txt); tw,th=b[2]-b[0],b[3]-b[1]; Wd,Hd=tw+120,th+110
    im=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([8,8,Wd-8,Hd-8],radius=18,outline=RED+(255,),width=14,fill=(0xEB,0xE6,0xD7,230))
    d.text((Wd/2,Hd/2),txt,font=fn,fill=RED+(255,),anchor='mm'); im.resize((w,int(Hd*w/Wd)),Image.LANCZOS).save(A+name+'.png')
stamp('ep2_stamp_use','نستخدمه لصالحنا',820)
stamp('ep2_stamp_ok','اعتمد',460)
print('ok')
