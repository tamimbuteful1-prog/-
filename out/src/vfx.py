import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from engine import OW,OH,S,SC,clamp01,ss,smoother
F=S+'fonts/'
IVORY=(0xEB,0xE6,0xD7); RED=(0xB5,0x3A,0x3A); WGREY=(0xD4,0xCD,0xBD); NAVY=(0x1C,0x20,0x27); CHAR=(0x2D,0x2F,0x33)
# ---------------- captions: (start, [(text,color)...], size)
def R(t): return (t,RED)
def I(t): return (t,IVORY)
def build_captions(T):
    C=[(T['hook']+0.1,[I('برأيي.. هاشتاق النقاب')]),(T['father'],[I('يستهدف '),R('الأب')]),(T['notniqab'],[I('وليس '),R('النقاب')]),
     (T['gerbner'],[I('نظرية '),R('الغرس الفكري')]),(T['repeat'],[R('تكرار '),I('الرسالة')]),(T['reality'],[I('يصير هو '),R('الواقع')]),
     (T['false'],[I('حتى لو كان '),R('مخالفاً للحقيقة')]),(T['east'],[I('شرقاً وغرباً')]),(T['extort'],[R('ابتزاز '),I('غير مباشر')]),
     (T['cost'],[I('تكاليف المعيشة')]),(T['family'],[I('هدم '),R('الأسرة')]),(T['girl'],[I('هدم علاقتها '),R('بأبوها')]),
     (T['market'],[I('هدف سهل '),R('لسوق متلهف')]),(T['benef'],[I('المستفيد: '),R('المال والنفوذ')]),(T['notwoman'],[I('وليس المرأة نفسها')]),
     (T['girls'],[R('يا بنات '),I('انتبهوا!')]),(T['notright'],[I('مو لحماية '),R('حق المرأة')]),(T['gap'],[R('ثغرة '),I('بين البنت وأبوها')]),
     (T['dismantle'],[I('تفكيك '),R('الأسرة')]),(T['interact'],[I('تفاعلنا '),R('يزيد انتشاره')]),(T['illogic'],[I('أغلب التفاعل '),R('ضده')]),
     (46.6,[I('أو من حسابات '),R('برا السعودية')]),(T['repeat2'],[R('التكرار '),I('= غرس فكري')]),(T['helped'],[I('غرس أفكار '),R('معادية')]),
     (T['solution'],[I('الحل: '),R('نتجاهله')]),(T['lives'],[I('يعيش '),R('بتفاعلنا')]),(T['dies'],[I('ويموت '),R('بتجاهلنا')]),
     (T['logic'],[I('فكروا '),R('بمنطق')]),(T['niqabfree'],[I('حرية شخصية '),R('من زمان')]),(T['crisis'],[I('ليش '),R('الآن؟')]),
     (T['law'],[I('الحرية '),R('تعززت')]),(T['lawname'],[I('قانون الأحوال الشخصية')]),(T['rights'],[I('بحكم '),R('القانون')]),
     (T['bond'],[I('مجتمع '),R('مترابط')]),(T['noext'],[I('لا يمكن '),R('ابتزاز البنت')]),(T['zain'],[I('يا زين '),R('أبوي')]),
     (T['oath'],[I('حبي وتقديري وإعجابي '),R('بأبوي')]),(T['snaps'],[I('وسنابات صديقاتي '),R('نفس الشي')]),(T['allgirls'],[I('وكل '),R('بنات السعودية')]),
     (T['abuy'],[I('خلونا نطلع هاشتاق')]),(T['abuytag'],[R('#أبوي_حياتي')])]
    out=[]
    for i,(t0,segs) in enumerate(C):
        t1=C[i+1][0]-0.12 if i+1<len(C) else T['end']-0.1
        t1=min(t1,t0+3.4)
        out.append((t0,t1,segs))
    return out
_fcache={}
def fnt(sz):
    if sz not in _fcache: _fcache[sz]=ImageFont.truetype(F+'Cairo-800.ttf',sz)
    return _fcache[sz]
def render_caption(segs,maxw=None):
    maxw=maxw or 940*SC
    segs=[(t.strip(),c) for t,c in segs if t.strip()]
    sz=int(96*SC)
    while True:
        f=fnt(sz); gap=sz*0.28
        boxes=[f.getbbox(t,direction='rtl') for t,_ in segs]
        widths=[b[2]-b[0] for b in boxes]
        tot=sum(widths)+gap*(len(segs)-1)
        if tot<=maxw or sz<int(56*SC): break
        sz-=4
    W=int(tot)+80; H=int(sz*1.9)
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    x=W-40
    for (t,c),b,w in zip(segs,boxes,widths):
        d.text((x-w-b[0],H//2),t,font=f,fill=c+(255,),anchor='lm',direction='rtl'); x-=w+gap
    a=np.asarray(im).astype(np.float32)/255
    sh=cv2.GaussianBlur(a[:,:,3],(0,0),10*SC)*0.75
    out=np.zeros_like(a); out[:,:,3]=np.clip(a[:,:,3]+sh*(1-a[:,:,3]),0,1)
    out[:,:,:3]=a[:,:,:3]*a[:,:,3:4]+np.array(NAVY,np.float32)/255*0.3*(sh*(1-a[:,:,3]))[...,None]
    return out
_ccache={}
def draw_captions(frame,caps,t):
    for i,(t0,t1,segs) in enumerate(caps):
        if not (t0-0.05<=t<=t1+0.3): continue
        if i not in _ccache: _ccache[i]=render_caption(segs)
        c=_ccache[i]
        ui=clamp01((t-t0)/0.45); uo=clamp01((t-t1)/0.3)
        e=smoother(ui); op=e*(1-ss(uo))
        if op<=0.01: continue
        blur=((1-e)*10+ss(uo)*8)*SC
        dy=((1-e)*34-ss(uo)*14)*SC; sc=1+(1-e)*0.06
        src=c
        if blur>0.5:
            k=int(blur)*2+1; src=cv2.GaussianBlur(c,(k,k),blur/2)
        h,w=src.shape[:2]
        cx,cy=OW/2,OH*0.79+dy
        M=np.array([[sc,0,cx-w*sc/2],[0,sc,cy-h*sc/2]])
        x0,y0=int(max(0,cx-w*sc/2)),int(max(0,cy-h*sc/2)); x1,y1=int(min(OW,cx+w*sc/2+1)),int(min(OH,cy+h*sc/2+1))
        M[0,2]-=x0; M[1,2]-=y0
        o=cv2.warpAffine(src,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
        roi=frame[y0:y1,x0:x1]; roi[:]=roi*(1-o[:,:,3:4]*op)+o[:,:,:3]*op
# ---------------- atmosphere: light beam + dust
yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32)
def beam_mask(t):
    # diagonal shaft of light from upper-left, slowly breathing
    ang=math.radians(-28+2*math.sin(t*0.13)); nx,ny=math.cos(ang),math.sin(ang)
    d=(xx-OW*0.18)*(-ny)+(yy-0)*nx
    width=(380+40*math.sin(t*0.21))*SC
    m=np.exp(-(d/width)**2)*np.clip(1-yy/(OH*1.15),0,1)
    return m
class Dust:
    def __init__(s,n=140,seed=4):
        r=np.random.default_rng(seed)
        s.p=r.random((n,2))*[OW*1.4,OH*1.2]-[OW*0.2,OH*0.1]; s.z=r.random(n)**1.6   # 0 far .. 1 near lens
        s.v=(r.random((n,2))-0.5)*[14,10]; s.ph=r.random(n)*6.28
        s.spr={}
    def sprite(s,rad):
        rad=max(1,int(rad))
        if rad not in s.spr:
            k=rad*4+1; g=np.zeros((k,k),np.float32); cv2.circle(g,(k//2,k//2),rad,1,-1,cv2.LINE_AA)
            s.spr[rad]=cv2.GaussianBlur(g,(0,0),max(0.8,rad*0.5))
        return s.spr[rad]
    def draw(s,frame,t,camxy,camw,beam):
        cx,cy=camxy
        add=np.zeros((OH,OW),np.float32)
        for i in range(len(s.z)):
            z=s.z[i]; par=0.15+1.4*z
            x=(s.p[i,0]+s.v[i,0]*t-cx*OW/camw*0.06*par)%(OW*1.4)-OW*0.2
            y=(s.p[i,1]+s.v[i,1]*t+8*math.sin(t*0.7+s.ph[i])-cy*OW/camw*0.06*par)%(OH*1.2)-OH*0.1
            rad=1+z*z*16*SC; g=s.sprite(rad); k=g.shape[0]
            x0,y0=int(x)-k//2,int(y)-k//2
            if x0<0 or y0<0 or x0+k>OW or y0+k>OH: continue
            b=beam[int(y),int(x)]
            inten=(0.10+0.9*b)*(0.55 if z>0.7 else 1.0)*(0.5+0.5*math.sin(t*1.3+s.ph[i])**2)
            add[y0:y0+k,x0:x0+k]+=g*inten*(0.55-0.25*z)
        frame+=add[...,None]*np.array([1.0,0.95,0.86],np.float32)*0.55
# ---------------- grading & lens
def palette_grade(frame,warm):
    lum=frame@np.array([0.299,0.587,0.114],np.float32)
    lum=lum[...,None]
    navy=np.array(NAVY,np.float32)/255; char=np.array(CHAR,np.float32)/255; grey=np.array(WGREY,np.float32)/255; ivory=np.array(IVORY,np.float32)/255
    l=np.clip(lum,0,1)
    gm=np.where(l<0.25, navy*0.7+(navy-navy*0.7)*(l/0.25),
       np.where(l<0.5, navy+(char*1.6-navy)*((l-0.25)/0.25),
       np.where(l<0.8, char*1.6+(grey-char*1.6)*((l-0.5)/0.3), grey+(ivory-grey)*np.clip((l-0.8)/0.2,0,1))))
    r,g,b=frame[...,0:1],frame[...,1:2],frame[...,2:3]
    redness=np.clip((r-np.maximum(g,b))*4-0.15,0,1)       # keep theme reds alive
    amt=0.42*(1-redness)
    out=frame*(1-amt)+gm*amt
    lum2=out@np.array([0.299,0.587,0.114],np.float32)
    out=lum2[...,None]+(out-lum2[...,None])*(0.92+0.25*redness)
    return out
def bloom(frame):
    small=cv2.resize(frame,(OW//6,OH//6),interpolation=cv2.INTER_AREA)
    hi=np.clip(small-0.62,0,1)*1.6
    b=cv2.GaussianBlur(hi,(0,0),9)+cv2.GaussianBlur(hi,(0,0),3)*0.5
    b=cv2.resize(b,(OW,OH),interpolation=cv2.INTER_LINEAR)
    return frame+b*np.array([1.0,0.82,0.75],np.float32)*0.38
def chroma(frame,amt=0.0022):
    out=frame.copy()
    for ch,s in ((0,1+amt),(2,1-amt)):
        M=np.array([[s,0,OW/2*(1-s)],[0,s,OH/2*(1-s)]],np.float32)
        out[...,ch]=cv2.warpAffine(frame[...,ch],M,(OW,OH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return out
def light_leak(frame,t,events):
    for (te,col,side) in events:
        u=(t-te)/0.9
        if not (0<=u<=1): continue
        e=smoother(u); x=(-0.4+1.8*e)*OW if side>0 else (1.4-1.8*e)*OW
        g=np.exp(-(((xx-x)/(OW*0.35))**2+((yy-OH*0.45)/(OH*0.6))**2))*math.sin(math.pi*u)
        streak=np.exp(-((yy-OH*0.45)/(14*SC))**2)*np.exp(-((xx-x)/(OW*0.9))**2)*math.sin(math.pi*u)
        c=np.array(col,np.float32)/255
        frame+=(g[...,None]*c*0.38+streak[...,None]*np.array([1,0.9,0.85],np.float32)*0.35)
def glitch(frame,t,windows,seed=0):
    for (a,b) in windows:
        if not (a<=t<=b): continue
        fi=int(t*30); r=np.random.default_rng(fi+seed)
        strength=math.sin(math.pi*(t-a)/(b-a))
        out=frame.copy()
        for _ in range(int(3+6*strength)):
            y0=int(r.integers(0,OH-60)); h=int(r.integers(8,70)); dx=int(r.integers(-40,40)*strength)
            out[y0:y0+h]=np.roll(frame[y0:y0+h],dx,axis=1)
        sh=int(10*strength)
        out[...,0]=np.roll(out[...,0],sh,axis=1); out[...,2]=np.roll(out[...,2],-sh,axis=1)
        frame[:]=out
