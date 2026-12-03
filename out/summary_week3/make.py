import sys, math, random, numpy as np, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/ep2')
from motion import paper
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'
F=S+'fonts/'; OUT='/home/user/-/out/summary_week3/'
import os; os.makedirs(OUT,exist_ok=True)
NAVY=(0x1C,0x20,0x27); CHAR=(0x2D,0x30,0x34); RED=(0xB6,0x3A,0x3B); IVORY=(0xEB,0xE7,0xD7); WGREY=(0xD4,0xCE,0xBD); INK=(0x18,0x24,0x2B); BLUE=(0x34,0x4B,0x71)
def f(n,s): return ImageFont.truetype(F+n,s)
def board(w,h,seed):
    b=paper(np.array(CHAR)/255*0.85,seed,w,h,0.05)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    v=np.exp(-(((xx-w*0.5)/(w*0.55))**2+((yy-h*0.45)/(h*0.6))**2))
    b=b*(0.55+0.55*v[...,None])
    return Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).convert('RGBA')
def sheet(w,h,col,seed):
    p=paper(np.array(col)/255,seed,w,h,0.03)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for (x0,y0,x1,y1) in [(0,0,w,h),(w,0,0,h)]:   # diagonal folds like the reference
        d=((xx-x0)*(y1-y0)-(yy-y0)*(x1-x0))/math.hypot(x1-x0,y1-y0)
        p-=(np.exp(-(d/2.2)**2)*0.05)[...,None]; p+=(np.exp(-((d-3)/2.5)**2)*0.02)[...,None]
    g=(1+0.05*(1-yy/h)-0.03*xx/w)[...,None]; p=np.clip(p*g,0,1)
    im=Image.fromarray((p*255).astype(np.uint8)).convert('RGBA')
    # dog-eared corner bottom-right
    d=ImageDraw.Draw(im); c=46
    d.polygon([(w-c,h),(w,h-c),(w,h)],fill=(0,0,0,0)); d.polygon([(w-c,h),(w,h-c),(w-c,h-c)],fill=(200,195,182,255))
    return im
def place(base,im,cx,cy,rot=0,shadow=True):
    im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    if shadow:
        a=np.array(im)[:,:,3]; sh=Image.fromarray(a).filter(ImageFilter.GaussianBlur(18))
        blk=Image.new('RGBA',im.size,(0,0,0,0)); blk.putalpha(sh.point(lambda v:int(v*0.6)))
        base.alpha_composite(blk,(int(cx-im.size[0]/2+14),int(cy-im.size[1]/2+22)))
    base.alpha_composite(im,(int(cx-im.size[0]/2),int(cy-im.size[1]/2)))
def pin(base,x,y,col=RED,r=16):
    d=ImageDraw.Draw(base)
    d.ellipse((x-r+6,y-r+10,x+r+6,y+r+10),fill=(0,0,0,90))
    d.ellipse((x-r,y-r,x+r,y+r),fill=col+(255,)); d.ellipse((x-r*0.45-3,y-r*0.45-3,x-r*0.05,y-r*0.05),fill=(255,255,255,160))
def thread(base,p0,p1,sag=60,col=(0x7B,0x34,0x35),w=4):
    d=ImageDraw.Draw(base); pts=[]
    for i in range(41):
        t=i/40; x=p0[0]+(p1[0]-p0[0])*t; y=p0[1]+(p1[1]-p0[1])*t+math.sin(math.pi*t)*sag; pts.append((x,y))
    d.line([(x+3,y+5) for x,y in pts],fill=(0,0,0,110),width=w+1); d.line(pts,fill=col+(255,),width=w)
def check(d,x,y,s,col):
    d.line([(x-s*0.5,y),(x-s*0.12,y+s*0.4),(x+s*0.55,y-s*0.5)],fill=col,width=int(s*0.16),joint='curve')
def cross(d,x,y,s,col):
    w=int(s*0.17); d.line([(x-s*0.4,y-s*0.4),(x+s*0.4,y+s*0.4)],fill=col,width=w); d.line([(x+s*0.4,y-s*0.4),(x-s*0.4,y+s*0.4)],fill=col,width=w)
# ===== Image 1: cover (16:9) =====
W,H=1600,900; im=board(W,H,11)
for p0,p1,s in [((-40,120),(330,330),80),((W+40,90),(1260,300),70),((-20,780),(300,640),-40),((W+30,760),(1300,620),-50)]: thread(im,p0,p1,s)
card=sheet(1120,520,CHAR,4); d=ImageDraw.Draw(card)
d.text((560,200),'ملخص الأسبوع الثالث',font=f('Cairo-800.ttf',92),fill=IVORY,anchor='mm',direction='rtl')
d.text((560,340),'#جندي_على_الحدود_الرقمية',font=f('Cairo-800.ttf',66),fill=IVORY,anchor='mm',direction='rtl')
d.line((390,420,730,420),fill=RED,width=7)
place(im,card,W/2,H/2+20,-1.5)
for x,y in [(330,330),(800,205),(1260,300)]: pin(im,x,y)
for x,y in [(300,640),(1300,620)]: pin(im,x,y,(150,150,150))
im.convert('RGB').save(OUT+'week3_cover.jpg',quality=94)
# ===== Image 2: checklist card (like the first summary) =====
W,H=1080,1350; im=board(W,H,12)
behind=sheet(420,900,WGREY,8); place(im,behind,W-60,560,4)
card=sheet(900,860,(0xE4,0xE1,0xD6),5); d=ImageDraw.Draw(card)
d.text((450,95),'أنت',font=f('Plex-500.ttf',44),fill=(110,110,108),anchor='mm',direction='rtl')
d.text((450,185),'جندي على الحدود الرقمية',font=f('Cairo-800.ttf',70),fill=INK,anchor='mm',direction='rtl')
d.line((240,262,660,262),fill=RED,width=7)
items=[('احظر المحتوى المستفز',True),('لا ترد ولا تقتبس',False),('لا تكمل الفيديو',False),('اصنع المحتوى اللي يمثلنا',True)]
for i,(t,ok) in enumerate(items):
    y=360+i*120
    d.text((760,y),t,font=f('Plex-700.ttf',54),fill=INK,anchor='rm',direction='rtl')
    (check if ok else cross)(d,820,y,52,(BLUE if ok else RED)+(255,))
place(im,card,W/2-10,560,0.6)
pin(im,W/2-10,155,(185,185,185),15)
strip=sheet(900,150,(0xE4,0xE1,0xD6),6); d=ImageDraw.Draw(strip)
d.text((450,78),'افرض سيادتك على حسابك',font=f('ArefRuqaa-700.ttf',62),fill=RED,anchor='mm',direction='rtl')
place(im,strip,W/2,1150,-0.8); pin(im,W/2,1082,(185,185,185),13)
thread(im,(W/2+430,930),(W+40,1010),30,RED,3)
im.convert('RGB').save(OUT+'week3_checklist.jpg',quality=94)
print('ok')
