# sticker / paper asset factory for the collage episode
import numpy as np, cv2, math, random
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'
F=S+'fonts/'; A=S+'assets/'; O=S+'ep2/assets/'
NAVY=(0x1C,0x20,0x27); CHAR=(0x2D,0x30,0x34); RED=(0xB6,0x3A,0x3B); IVORY=(0xEB,0xE7,0xD7); WGREY=(0xD4,0xCE,0xBD)
def font(n,s): return ImageFont.truetype(F+n,s)
rng=np.random.default_rng(7); R=random.Random(7)
def paper_tex(w,h,col,seed=0,grain=10):
    r=np.random.default_rng(seed)
    a=np.zeros((h,w,3),np.float32)+np.array(col,np.float32)
    n=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),1.0)
    n2=cv2.resize(r.standard_normal((max(2,h//40),max(2,w//40))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    fib=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),sigmaX=6,sigmaY=0.6)
    a+=(n*grain*0.5+n2*grain*0.6+fib*grain*0.5)[...,None]
    return np.clip(a,0,255)
def torn_mask(w,h,jag=10,seed=0,edges='tblr'):
    r=random.Random(seed); m=Image.new('L',(w,h),0); pts=[]
    def edge(p0,p1,on):
        n=max(4,int(math.hypot(p1[0]-p0[0],p1[1]-p0[1])/14)); out=[]
        for i in range(n):
            t=i/n; x=p0[0]+(p1[0]-p0[0])*t; y=p0[1]+(p1[1]-p0[1])*t
            if on:
                dx,dy=(p1[1]-p0[1]),-(p1[0]-p0[0]); L=math.hypot(dx,dy); j=r.uniform(-jag,jag)*0.5+jag*0.5
                x+=dx/L*j; y+=dy/L*j
            out.append((x,y))
        return out
    c=[(0,0),(w,0),(w,h),(0,h)]
    pts+=edge(c[0],c[1],'t' in edges)+edge(c[1],c[2],'r' in edges)+edge(c[2],c[3],'b' in edges)+edge(c[3],c[0],'l' in edges)
    ImageDraw.Draw(m).polygon(pts,fill=255)
    return np.array(m).astype(np.float32)/255
def to_rgba(rgb,a): return np.dstack([np.clip(rgb,0,255),np.clip(a*255,0,255)]).astype(np.uint8)
def save(name,arr): Image.fromarray(arr).save(O+name+'.png')
def diecut(img,border=14,col=(250,248,240)):
    """sticker: white die-cut border around alpha"""
    a=np.array(img).astype(np.float32); al=a[:,:,3]/255
    pad=border+6; a=np.pad(a,((pad,pad),(pad,pad),(0,0))); al=np.pad(al,pad)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(border*2+1,border*2+1))
    outer=cv2.GaussianBlur(cv2.dilate((al>0.4).astype(np.float32),k),(3,3),0.8)
    base=np.zeros_like(a); base[:,:,:3]=col; base[:,:,3]=outer*255
    fa=al[...,None]; base[:,:,:3]=base[:,:,:3]*(1-fa)+a[:,:,:3]*fa
    return Image.fromarray(base.astype(np.uint8))
def text_scrap(txt,fn,size,fg,bg,pad=(36,22),jag=7,seed=0,rot=0):
    f=font(fn,size); b=f.getbbox(txt,direction='rtl'); tw,th=b[2]-b[0],b[3]-b[1]
    w,h=tw+pad[0]*2,th+pad[1]*2
    tex=paper_tex(w,h,bg,seed,grain=9); m=torn_mask(w,h,jag,seed)
    im=Image.fromarray(to_rgba(tex,m)); d=ImageDraw.Draw(im)
    d.text((pad[0]-b[0],pad[1]-b[1]),txt,font=f,fill=fg+(255,),direction='rtl')
    if rot: im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    return im
# ---------- ransom-note title: الغرس الفكري (each word/half on its own scrap)
parts=[('الغرس','Cairo-800.ttf',230,IVORY,RED),('الفكري','Cairo-800.ttf',230,NAVY,IVORY)]
for i,(t,fn,sz,fg,bg) in enumerate(parts):
    save(f'title_{i}',np.array(text_scrap(t,fn,sz,fg,bg,seed=i+1,rot=[-4,3][i])))
# ---------- stamp-like stickers
def stamp(name,txt,size=150,col=RED,w=None,rot=-8,fill=None):
    f=font('Cairo-800.ttf',size); b=f.getbbox(txt,direction='rtl'); tw,th=b[2]-b[0],b[3]-b[1]
    W,H=tw+110,th+90
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([8,8,W-8,H-8],radius=20,outline=col+(255,),width=14,fill=(fill+(240,)) if fill else None)
    d.text((W/2,H/2),txt,font=f,fill=col+(255,),anchor='mm',direction='rtl')
    a=np.array(im).astype(np.float32)
    n=cv2.GaussianBlur(np.random.default_rng(len(txt)).random(a.shape[:2]).astype(np.float32),(0,0),1.4)
    a[:,:,3]*=np.clip(0.72+0.5*n,0,1)
    im=Image.fromarray(a.astype(np.uint8)).rotate(rot,expand=True,resample=Image.BICUBIC)
    im.save(O+name+'.png')
stamp('st_against','ضدنا!',190)
stamp('st_forus','لصالحنا',170,col=RED,rot=6,fill=IVORY)
# ---------- crosshair
W=900; im=Image.new('RGBA',(W,W),(0,0,0,0)); d=ImageDraw.Draw(im)
for r_,wd in [(400,26),(250,18)]: d.ellipse((W/2-r_,W/2-r_,W/2+r_,W/2+r_),outline=RED+(255,),width=wd)
for ang in range(0,360,90):
    x=math.cos(math.radians(ang)); y=math.sin(math.radians(ang))
    d.line((W/2+x*180,W/2+y*180,W/2+x*450,W/2+y*450),fill=RED+(255,),width=26)
d.ellipse((W/2-22,W/2-22,W/2+22,W/2+22),fill=RED+(255,))
im.save(O+'crosshair.png')
# ---------- crowd (people icons on ivory scrap) & connected community
def person(d,cx,cy,s,col):
    d.ellipse((cx-s*0.24,cy-s*1.0,cx+s*0.24,cy-s*0.52),fill=col)
    d.pieslice((cx-s*0.5,cy-s*0.38,cx+s*0.5,cy+s*0.62),180,360,fill=col)
    d.rectangle((cx-s*0.5,cy+s*0.11,cx+s*0.5,cy+s*0.55),fill=col)
def crowd(name,n_rows=2,per=5,s=120,bg=WGREY,col=CHAR,links=False):
    w=int(per*s*1.25+120); h=int(n_rows*s*1.9+120)
    tex=paper_tex(w,h,bg,3); m=torn_mask(w,h,9,4)
    im=Image.fromarray(to_rgba(tex,m)); d=ImageDraw.Draw(im)
    pos=[]
    for r_ in range(n_rows):
        for c in range(per-(r_%2)):
            cx=60+s*0.7+c*s*1.25+(r_%2)*s*0.62; cy=60+s*1.2+r_*s*1.85
            pos.append((cx,cy))
    if links:
        for i,p in enumerate(pos):
            for q in pos[i+1:]:
                if math.hypot(p[0]-q[0],p[1]-q[1])<s*1.9:
                    d.line((p[0],p[1]-s*0.7,q[0],q[1]-s*0.7),fill=RED+(255,),width=7)
    for p in pos: person(d,p[0],p[1],s,col+(255,))
    if links:
        for p in pos: d.ellipse((p[0]-11,p[1]-s*0.7-11,p[0]+11,p[1]-s*0.7+11),fill=RED+(255,))
    im.save(O+name+'.png')
crowd('crowd',2,5,120)
crowd('community',3,4,130,bg=IVORY,col=NAVY,links=True)
# ---------- big question mark & arrow
f=font('Cairo-800.ttf',560); qm=Image.new('RGBA',(700,1000),(0,0,0,0)); ImageDraw.Draw(qm).text((350,500),'؟',font=f,fill=RED+(255,),anchor='mm')
diecut(qm,16).save(O+'qmark.png')
ar=Image.new('RGBA',(700,300),(0,0,0,0)); d=ImageDraw.Draw(ar)
d.rectangle((40,110,520,190),fill=IVORY+(255,)); d.polygon([(500,30),(680,150),(500,270)],fill=IVORY+(255,))
diecut(ar,12,col=RED).save(O+'arrow.png')
# ---------- feed post card (generic, repeated in the 'repetition' scene)
def post(name,seed):
    w,h=560,420; tex=paper_tex(w,h,IVORY,seed,6); m=np.ones((h,w),np.float32)
    im=Image.fromarray(to_rgba(tex,m)); d=ImageDraw.Draw(im)
    d.ellipse((w-110,30,w-30,110),fill=WGREY+(255,)); d.rounded_rectangle((w-380,45,w-130,70),10,fill=(190,184,170,255)); d.rounded_rectangle((w-320,85,w-130,100),8,fill=(205,200,188,255))
    d.rounded_rectangle((40,140,w-40,330),22,fill=CHAR+(255,))
    d.ellipse((w/2-50,185,w/2+50,285),outline=IVORY+(255,),width=10); d.ellipse((w/2-18,217,w/2+18,253),fill=IVORY+(255,))
    for i in range(3): d.rounded_rectangle((60+i*170,355,140+i*170,380),8,fill=(195,190,178,255))
    diecut(im,10).save(O+name+'.png')
post('post',1)
# ---------- keyword scraps (minimal on-screen text)
for name,txt,fg,bg,sz in [('kw_repeat','التكرار',IVORY,RED,150),('kw_view','= نظرتنا',NAVY,IVORY,130),
    ('kw_awareness','الوعي',NAVY,IVORY,150),('kw_knowledge','المعرفة',IVORY,NAVY,150),('kw_positive','الإيجابية',NAVY,WGREY,150),
    ('kw_how','كيف يعني؟',IVORY,RED,200),('kw_success','قصص نجاح',NAVY,IVORY,140),('kw_bond','ترابطنا',IVORY,NAVY,150),
    ('kw_achieve','إنجازاتنا',NAVY,WGREY,140),('kw_culture','ثقافتنا',IVORY,RED,150),('kw_world','للعالم',NAVY,IVORY,120),
    ('kw_values','قيمنا',NAVY,IVORY,170),('kw_identity','هويتنا',IVORY,RED,210),('kw_us','إحنا',IVORY,NAVY,170)]:
    text_scrap(txt,'Cairo-800.ttf',sz,fg,bg,seed=hash(name)%999,rot=R.uniform(-5,5)).save(O+name+'.png')
# ---------- simple icon stickers: star medal, globe, sun-plus, rising chart
def icon(name,draw,W=520):
    im=Image.new('RGBA',(W,W),(0,0,0,0)); draw(ImageDraw.Draw(im),W); diecut(im,14).save(O+name+'.png')
def star(d,W):
    c=W/2; pts=[]
    for i in range(10):
        r_=W*0.45 if i%2==0 else W*0.19; a=-math.pi/2+i*math.pi/5; pts.append((c+r_*math.cos(a),c+r_*math.sin(a)))
    d.polygon(pts,fill=RED+(255,))
def globe(d,W):
    c=W/2; r_=W*0.44; d.ellipse((c-r_,c-r_,c+r_,c+r_),fill=NAVY+(255,))
    for k in (0.35,0.7): d.ellipse((c-r_*k,c-r_,c+r_*k,c+r_),outline=IVORY+(255,),width=10)
    d.line((c,c-r_,c,c+r_),fill=IVORY+(255,),width=10)
    for y in (-0.5,0,0.5): hw=r_*math.sqrt(1-y*y); d.line((c-hw,c+y*r_,c+hw,c+y*r_),fill=IVORY+(255,),width=10)
def chart(d,W):
    for i,hh in enumerate([0.25,0.42,0.6,0.82]):
        d.rectangle((W*0.12+i*W*0.2,W*(0.92-hh),W*0.12+i*W*0.2+W*0.14,W*0.92),fill=(NAVY if i<3 else RED)+(255,))
    d.line((W*0.12,W*0.6,W*0.4,W*0.45,W*0.6,W*0.32,W*0.88,W*0.1),fill=RED+(255,),width=18)
def plus(d,W):
    c=W/2; d.ellipse((W*0.1,W*0.1,W*0.9,W*0.9),fill=RED+(255,)); d.rectangle((c-30,W*0.25,c+30,W*0.75),fill=IVORY+(255,)); d.rectangle((W*0.25,c-30,W*0.75,c+30),fill=IVORY+(255,))
icon('ic_star',star); icon('ic_globe',globe); icon('ic_chart',chart); icon('ic_plus',plus)
# ---------- photo cut-outs as stickers (from the existing desk objects)
for name,src,w in [('ph_glasses','glasses',900),('ph_magnifier','magnifier',600),('ph_notebook','notebook',760),('ph_laptop','laptop',900),
                   ('ph_polaroid','polaroid',860),('ph_coffee','coffee',520),('ph_phone','phone',420)]:
    im=Image.open(A+src+'.png').convert('RGBA'); sc=w/im.size[0]; im=im.resize((w,int(im.size[1]*sc)),Image.LANCZOS)
    diecut(im,12).save(O+name+'.png')
# ---------- end card papers
end=text_scrap('جندي على الحدود الرقمية','Cairo-800.ttf',96,IVORY,NAVY,pad=(50,40),seed=31)
end.save(O+'end_title.png')
import qrcode
qr=qrcode.QRCode(border=1,box_size=16); qr.add_data('https://tamimimpact.com/'); qr.make()
qi=qr.make_image(fill_color=NAVY,back_color=IVORY).convert('RGBA').resize((420,420),Image.NEAREST)
card=Image.new('RGBA',(520,600),IVORY+(255,)); card.paste(qi,(50,40)); ImageDraw.Draw(card).text((260,530),'منصة معيار',font=font('Cairo-800.ttf',64),fill=NAVY,anchor='mm')
diecut(card,10).save(O+'end_qr.png')
print('ok')
