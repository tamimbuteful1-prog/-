import cv2, numpy as np, math
from PIL import Image
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'
A=S+'assets/'
import os
SC=float(os.environ.get('SCALE','1'))
OW,OH=int(round(1080*SC/2)*2),int(round(1920*SC/2)*2)
# ---------------- easing / interpolation
def ss(x): x=min(max(x,0.0),1.0); return x*x*(3-2*x)
def smoother(x): x=min(max(x,0.0),1.0); return x*x*x*(x*(6*x-15)+10)
def clamp01(x): return min(max(x,0.0),1.0)
def pchip(ts,vs,t):
    ts=np.asarray(ts,float); vs=np.asarray(vs,float); n=len(ts)
    if t<=ts[0]: return vs[0]
    if t>=ts[-1]: return vs[-1]
    h=np.diff(ts); d=np.diff(vs)/h
    m=np.zeros(n)
    for k in range(1,n-1):
        if d[k-1]*d[k]<=0: m[k]=0
        else:
            w1=2*h[k]+h[k-1]; w2=h[k]+2*h[k-1]; m[k]=(w1+w2)/(w1/d[k-1]+w2/d[k])
    m[0]=0; m[-1]=0
    k=np.searchsorted(ts,t)-1; s=(t-ts[k])/h[k]
    h00=2*s**3-3*s**2+1; h10=s**3-2*s**2+s; h01=-2*s**3+3*s**2; h11=s**3-s**2
    return h00*vs[k]+h10*h[k]*m[k]+h01*vs[k+1]+h11*h[k]*m[k+1]
class Camera:
    def __init__(s,keys): # keys: (t,x,y,w,rot)
        k=np.array(keys,float); s.t=k[:,0]; s.x=k[:,1]; s.y=k[:,2]; s.lw=np.log(k[:,3]); s.r=k[:,4]
    def at(s,t):
        x=pchip(s.t,s.x,t); y=pchip(s.t,s.y,t); w=math.exp(pchip(s.t,s.lw,t)); r=pchip(s.t,s.r,t)
        # subtle handheld drift (low-frequency)
        x+= 3.0*math.sin(t*0.71+1.3)+1.6*math.sin(t*1.37)
        y+= 2.6*math.sin(t*0.53+0.4)+1.4*math.sin(t*1.11+2)
        r+= 0.12*math.sin(t*0.43+0.9)
        return x,y,w,r
def cam_matrix(cx,cy,w,rot,par=1.0):
    # world -> screen ; par = parallax depth factor (1 = desk plane)
    s=OW/w*par; th=math.radians(rot); c,si=math.cos(th)*s,math.sin(th)*s
    return np.array([[c,-si,OW/2-(c*cx-si*cy)],[si,c,OH/2-(si*cx+c*cy)]],np.float64)
def compose(M2,M1): # apply M1 then M2 (2x3)
    a=np.vstack([M2,[0,0,1]]); b=np.vstack([M1,[0,0,1]]); return (a@b)[:2]
# ---------------- sprites
class Sprite:
    def __init__(s,img):
        if isinstance(img,str): img=Image.open(A+img+'.png').convert('RGBA')
        a=np.asarray(img).astype(np.float32)/255.0
        a[:,:,:3]*=a[:,:,3:4]  # premultiply
        s.levels=[a]
        while min(s.levels[-1].shape[:2])>64 and len(s.levels)<6:
            s.levels.append(cv2.pyrDown(s.levels[-1]))
        s.h,s.w=a.shape[:2]
        al=a[:,:,3]
        small=cv2.resize(al,(max(8,s.w//4),max(8,s.h//4)),interpolation=cv2.INTER_AREA)
        pad=48
        sm=cv2.copyMakeBorder(small,pad,pad,pad,pad,cv2.BORDER_CONSTANT,0)
        s.sh_pad=pad*4
        s.sh_contact=cv2.GaussianBlur(sm,(0,0),1.5)
        s.sh_wide=cv2.GaussianBlur(sm,(0,0),7)
        s.sh_lift=cv2.GaussianBlur(sm,(0,0),16)
_cache={}
def spr(name):
    if name not in _cache: _cache[name]=Sprite(name)
    return _cache[name]
def warp_into(frame,src,M,alpha_mul=1.0,mode='over',tint=None):
    """src premultiplied RGBA float; M maps src px -> screen px."""
    h,w=src.shape[:2]
    pts=np.array([[0,0,1],[w,0,1],[0,h,1],[w,h,1]],float)@M.T
    x0=int(max(0,math.floor(pts[:,0].min())-2)); x1=int(min(OW,math.ceil(pts[:,0].max())+2))
    y0=int(max(0,math.floor(pts[:,1].min())-2)); y1=int(min(OH,math.ceil(pts[:,1].max())+2))
    if x1<=x0 or y1<=y0: return
    Mr=M.copy(); Mr[0,2]-=x0; Mr[1,2]-=y0
    out=cv2.warpAffine(src,Mr,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    if out.ndim==2: out=out[...,None]
    roi=frame[y0:y1,x0:x1]
    if mode=='over':
        a=out[:,:,3:4]*alpha_mul
        roi[:]=roi*(1-a)+out[:,:,:3]*alpha_mul
    elif mode=='shadow':  # out single channel alpha -> darken
        a=out[:,:,0:1]*alpha_mul
        col=np.array(tint if tint is not None else (0.02,0.025,0.035),np.float32)
        roi[:]=roi*(1-a)+col*a
    elif mode=='multiply':
        a=out[:,:,3:4]*alpha_mul
        unp=np.where(out[:,:,3:4]>1e-4,out[:,:,:3]/np.maximum(out[:,:,3:4],1e-4),1)
        roi[:]=roi*(1-a)+roi*unp*a
class Item:
    """An object lying on the desk."""
    def __init__(s,name,x,y,w=None,rot=0.0,z=0,scale=None,**kw):
        s.name=name; s.sp=spr(name) if isinstance(name,str) else name
        s.x,s.y,s.rot,s.z=x,y,rot,z
        s.scale=scale if scale is not None else (w/s.sp.w)
        s.t_in=kw.get('t_in',-99); s.drop=kw.get('drop','none')   # none|drop|slide|stamp|fade
        s.dur_in=kw.get('dur_in',0.55); s.from_dx=kw.get('from_dx',0); s.from_dy=kw.get('from_dy',-260)
        s.t_out=kw.get('t_out',1e9); s.out=kw.get('out','fade'); s.dur_out=kw.get('dur_out',0.5)
        s.out_dx=kw.get('out_dx',0); s.out_dy=kw.get('out_dy',0)
        s.height=kw.get('height',0.0)     # resting elevation (thickness) for shadows
        s.mode=kw.get('mode','over'); s.opacity=kw.get('opacity',1.0)
        s.reveal=kw.get('reveal',None)    # (t0,t1) right->left ink reveal
        s.shadow=kw.get('shadow',1.0); s.dim=kw.get('dim',1.0); s.dyn=kw.get('dyn',None); s.anim=kw.get('anim',None)
    def state(s,t):
        x,y,rot,sc,lift,op=s.x,s.y,s.rot,s.scale,0.0,s.opacity
        if t<s.t_in: return None
        u=(t-s.t_in)/s.dur_in
        if u<1:
            if s.drop=='drop':
                e=smoother(u)
                # overshoot settle on scale + lift (falls from above the lens)
                lift=(1-e)*1.0
                sc=s.scale*(1+0.35*(1-e)) 
                x+=s.from_dx*(1-e); y+=s.from_dy*(1-e); rot+= (1-e)*-9
                op=op*min(1,u*4)
            elif s.drop=='slide':
                e=smoother(u); x+=s.from_dx*(1-e); y+=s.from_dy*(1-e); rot+=(1-e)*6; lift=0.25*math.sin(math.pi*e)
            elif s.drop=='stamp':
                e=clamp01(u*1.6); e2=1-(1-e)**3
                sc=s.scale*(1.0+0.9*(1-e2)); rot+=(1-e2)*14; op=op*min(1,e*2.5)
                lift=(1-e2)*0.8
            elif s.drop=='pop':
                e=clamp01(u); c1=1.9; c3=c1+1
                bo=1+c3*(e-1)**3+c1*(e-1)**2          # back-out overshoot
                sc=s.scale*(0.25+0.75*bo); op=op*min(1,e*4); lift=(1-e)*0.35; rot+=(1-e)*-8
            elif s.drop=='fade':
                op=op*ss(u)
        if t>s.t_out:
            v=clamp01((t-s.t_out)/s.dur_out)
            if s.out=='fade': op*=1-ss(v)
            elif s.out=='slide':
                e=smoother(v); x+=s.out_dx*e; y+=s.out_dy*e; rot+=e*-5; lift=max(lift,0.25*math.sin(math.pi*min(1,e*1.2)))
                op*=1-ss(clamp01((v-0.7)/0.3)) if s.out_dx==0 and s.out_dy==0 else 1
        if s.anim: x,y,rot,sc,lift,op=s.anim(t,x,y,rot,sc,lift,op)
        return x,y,rot,sc,lift,op
    def local_matrix(s,x,y,rot,sc,lift):
        th=math.radians(rot); c,si=math.cos(th)*sc,math.sin(th)*sc
        w,h=s.sp.w,s.sp.h
        return np.array([[c,-si,x-(c*w/2-si*h/2)],[si,c,y-(si*w/2+c*h/2)]])
