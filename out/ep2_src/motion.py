import numpy as np, cv2, math, sys, subprocess, os, random
from PIL import Image
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/ep2/'
O=S+'assets/'
W,H,FPS=1080,1920,30
NAVY=np.array([0x1C,0x20,0x27])/255; CHAR=np.array([0x2D,0x30,0x34])/255; RED=np.array([0xB6,0x3A,0x3B])/255
IVORY=np.array([0xEB,0xE7,0xD7])/255; WGREY=np.array([0xD4,0xCE,0xBD])/255
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ss(x): x=clamp(x); return x*x*(3-2*x)
def expo_out(x): x=clamp(x); return 1-2**(-10*x) if x<1 else 1
def back_out(x,s=2.2): x=clamp(x)-1; return 1+(s+1)*x**3+s*x**2
# ---------------- textures
def paper(col,seed,w=W+240,h=H+240,grain=0.035):
    r=np.random.default_rng(seed)
    a=np.zeros((h,w,3),np.float32)+col
    n=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),1.0)
    n2=cv2.resize(r.standard_normal((h//60,w//60)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    fib=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),sigmaX=8,sigmaY=0.7)
    a+=(n*grain*0.55+n2*grain*0.28+fib*grain*0.45)[...,None]
    # faint creases
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for (x0,y0,x1,y1) in [(0,h*0.37,w,h*0.42),(w*0.62,0,w*0.55,h)]:
        d=((xx-x0)*(y1-y0)-(yy-y0)*(x1-x0))/math.hypot(x1-x0,y1-y0)
        a-=(np.exp(-(d/2.5)**2)*0.05)[...,None]; a+=(np.exp(-((d-4)/3)**2)*0.025)[...,None]
    return np.clip(a,0,1)
BG={}
def bg(name):
    if name not in BG:
        col,seed={'navy':(NAVY,1),'ivory':(IVORY,2),'char':(CHAR,3),'red':(RED,4),'grey':(WGREY,5)}[name]
        BG[name]=paper(col,seed)
    return BG[name]
# ---------------- sprites
class Spr:
    def __init__(s,name):
        im=np.array(Image.open(O+name+'.png').convert('RGBA')).astype(np.float32)/255
        ys,xs=np.where(im[:,:,3]>0.02); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]
        im[:,:,:3]*=im[:,:,3:4]; s.img=im; s.h,s.w=im.shape[:2]
        p=40; a=np.pad(im[:,:,3],p); s.pad=p
        s.sh=cv2.GaussianBlur(a,(0,0),10)
_c={}
def spr(n):
    if n not in _c: _c[n]=Spr(n)
    return _c[n]
def put(fr,name,cx,cy,w=None,scale=1.0,rot=0.0,op=1.0,shadow=0.55,lift=0.0):
    if op<=0.003 or scale<=0.003: return
    s=spr(name); k=(w/s.w if w else 1.0)*scale
    th=math.radians(rot); c,si=math.cos(th)*k,math.sin(th)*k
    def M(ox,oy,ww,hh,dx=0,dy=0):
        return np.array([[c,-si,cx+dx-(c*ww/2-si*hh/2)],[si,c,cy+dy-(si*ww/2+c*hh/2)]],np.float32)
    if shadow>0:
        hh,ww=s.sh.shape; off=10+lift*40
        blend(fr,s.sh[...,None],M(0,0,ww,hh,off*0.6,off),shadow*op,'shadow')
    blend(fr,s.img,M(0,0,s.w,s.h),op,'over')
def blend(fr,src,Mt,op,mode):
    h,w=src.shape[:2]
    P=np.array([[0,0,1],[w,0,1],[0,h,1],[w,h,1]],np.float32)@Mt.T
    x0=int(max(0,P[:,0].min()-2)); x1=int(min(fr.shape[1],P[:,0].max()+2)); y0=int(max(0,P[:,1].min()-2)); y1=int(min(fr.shape[0],P[:,1].max()+2))
    if x1<=x0 or y1<=y0: return
    m=Mt.copy(); m[0,2]-=x0; m[1,2]-=y0
    o=cv2.warpAffine(src,m,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
    if o.ndim==2: o=o[...,None]
    roi=fr[y0:y1,x0:x1]
    if mode=='over': roi[:]=roi*(1-o[:,:,3:4]*op)+o[:,:,:3]*op
    else: roi[:]=roi*(1-o[:,:,0:1]*op*0.8)
# ---------------- animation helpers -> (scale, rot_add, op, dx, dy, lift)
def pop(t,t0,dur=0.32):
    u=(t-t0)/dur
    if u<0: return None
    e=back_out(u); return dict(scale=max(0.01,e),op=clamp(u*4),rot=(1-clamp(u))*-12,lift=(1-clamp(u))*0.6)
def slam(t,t0,dur=0.22):
    u=(t-t0)/dur
    if u<0: return None
    e=1-(1-clamp(u))**3; return dict(scale=1+1.4*(1-e),op=clamp(u*3),rot=(1-e)*10,lift=(1-e)*1.2)
def slide(t,t0,dx,dy,dur=0.38):
    u=(t-t0)/dur
    if u<0: return None
    e=expo_out(u); return dict(dx=dx*(1-e),dy=dy*(1-e),op=1.0,lift=(1-e)*0.5)
def P(fr,name,t,anim,cx,cy,w=None,rot=0,**kw):
    if anim is None: return
    put(fr,name,cx+anim.get('dx',0),cy+anim.get('dy',0),w=w,scale=anim.get('scale',1),rot=rot+anim.get('rot',0),op=anim.get('op',1),lift=anim.get('lift',0),**kw)
def shake(t,hits,amp=18):
    dx=dy=0
    for h in hits:
        u=t-h
        if 0<=u<0.35:
            e=math.exp(-u*12); dx+=amp*e*math.sin(u*90); dy+=amp*e*math.cos(u*77)
    return dx,dy
def base(name,t,t0,push=0.05,dur=4.0):
    """paper background with slow push-in"""
    b=bg(name); z=1+push*clamp((t-t0)/dur)
    M=np.array([[z,0,W/2-z*(b.shape[1]/2)],[0,z,H/2-z*(b.shape[0]/2)]],np.float32)
    return cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_LINEAR)
def thread(fr,p0,p1,u,col=RED,width=6):
    if u<=0: return
    p0=np.array(p0,float);p1=np.array(p1,float); mid=(p0+p1)/2+np.array([0,60])
    ts=np.linspace(0,clamp(u),40)[:,None]; pts=(1-ts)**2*p0+2*(1-ts)*ts*mid+ts**2*p1
    m=np.zeros((H,W),np.uint8); cv2.polylines(m,[np.round(pts*8).astype(np.int32)],False,255,width,cv2.LINE_AA,shift=3)
    a=(m.astype(np.float32)/255)[...,None]; fr[:]=fr*(1-a)+col*a
