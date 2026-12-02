import sys, os, math, subprocess, time
import numpy as np, cv2
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(__file__))
import importlib
_scn=importlib.import_module(os.environ.get('SCENE','scene3'))
globals().update({k:v for k,v in vars(_scn).items() if not k.startswith('__')})
import vfx
if 'CAPS' not in globals(): CAPS=vfx.build_captions(T)
DUST=vfx.Dust()
if 'father' in T: _LEAKS3=[(T['father']-0.3,vfx.RED,1),(T['girls']-0.3,vfx.RED,-1),(T['solution']-0.2,vfx.IVORY,1),(T['zain']-0.3,(230,160,90),-1),(T['end']-0.2,vfx.RED,1),(T['gerbner']-0.3,vfx.WGREY,-1),(T['logic']-0.3,vfx.WGREY,1)]
if 'father' in T: _GLITCH3=[(0.3,0.9),(T['interact']+0.05,T['interact']+0.5),(T['repeat2'],T['repeat2']+0.4)]
FPS=30
# ---------------- desk: planks cut from the wood texture
def build_desk():
    wood=np.asarray(Image.open(A+'wood.png').convert('RGB')).astype(np.float32)
    th,tw=wood.shape[:2]
    WX,WY=4600,12000; TS=1.6   # world units per texel
    cw,ch=int(WX/TS),int(WY/TS); desk=np.zeros((ch,cw,3),np.float32)
    r=random.Random(3); y=0; ph=300
    while y<ch:
        sy=r.randint(0,th-ph); row=wood[sy:sy+ph]
        if r.random()<0.5: row=row[:,::-1]
        strip=np.concatenate([row,row[:,::-1],row,row[:,::-1]],1)
        off=r.randint(0,tw); strip=np.roll(strip,off,1)[:, :cw]
        strip=strip*r.uniform(0.86,1.1)
        h=min(ph,ch-y); desk[y:y+h]=strip[:h]
        # plank seam: dark groove + faint bevel highlight
        desk[y:y+2]*=0.35; desk[y+2:y+4]*=1.18
        y+=ph
    # broad light variation so it does not look tiled
    n=cv2.resize(np.random.default_rng(1).random((12,6)).astype(np.float32),(cw,ch),interpolation=cv2.INTER_CUBIC)
    desk*=(0.82+0.3*n)[...,None]
    desk=np.clip(desk,0,255).astype(np.uint8)
    lv=[desk]
    for _ in range(4): lv.append(cv2.pyrDown(lv[-1]))
    return lv,TS
DESK=None
def init():
    global DESK, GRAIN, PHONE_CACHE
    DESK=build_desk()
    rng=np.random.default_rng(9)
    GRAIN=[cv2.GaussianBlur(rng.standard_normal((OH,OW)).astype(np.float32),(0,0),0.7) for _ in range(6)]
    PHONE_CACHE={}
    for it in items: it.sp  # sprites already loaded
yyg,xxg=np.mgrid[0:OH,0:OW].astype(np.float32)
RAD=np.sqrt(((xxg-OW/2)/(OW*0.62))**2+((yyg-OH/2)/(OH*0.55))**2)
ATT=np.clip(1.0-0.42*np.clip(RAD-0.35,0,1.2)**1.6,0,1)[...,None]          # attention light
DOFM=np.clip((RAD-0.55)/0.6,0,1)[...,None]                                 # edges out of focus
WARMSPOT=np.exp(-(((xxg-OW*0.45)/(OW*0.55))**2+((yyg-OH*0.42)/(OH*0.42))**2))[...,None]
def level_for(scale):
    L=0
    while scale<0.5 and L<5: scale*=2; L+=1
    return L
def item_matrix(it,st,M,camw):
    x,y,rot,sc,lift,op=st
    Ml=it.local_matrix(x,y,rot,sc,lift)
    Mw=compose(M,Ml)
    # perspective: things with height / lifted toward lens appear larger & pushed outward
    D=camw*1.3; hgt=it.height+lift*camw*0.35
    k=D/max(D-hgt,D*0.2)
    P=np.array([[k,0,OW/2*(1-k)],[0,k,OH/2*(1-k)]])
    return compose(P,Mw),lift,op,k
if 'LEAKS' not in globals(): LEAKS=_LEAKS3 if 'father' in T else []
if 'GLITCH' not in globals(): GLITCH=_GLITCH3 if 'father' in T else []
def draw_desk(frame,M):
    lv,TS=DESK
    s=math.sqrt(abs(np.linalg.det(M[:,:2])))*TS
    L=level_for(s); src=lv[min(L,len(lv)-1)]; f=2**L
    Md=compose(M,np.array([[TS*f,0,0],[0,TS*f,0]]))
    frame[:]=cv2.warpAffine(src,Md,(OW,OH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255
def draw_item(frame,it,st,M,camw,t):
    Mi,lift,op,k=item_matrix(it,st,M,camw)
    sp=it.sp
    if op<=0.003: return
    scale=math.sqrt(abs(np.linalg.det(Mi[:,:2])))
    # shadows (light from top-left)
    if it.shadow>0:
        px_per_world=OW/camw
        sx=sp.w/sp.sh_contact.shape[1]*1.0; sx=(sp.w)/(sp.sh_contact.shape[1]-96); sy=(sp.h)/(sp.sh_contact.shape[0]-96)
        Msh=compose(Mi,np.array([[sx,0,-48*sx],[0,sy,-48*sy]]))
        h=it.height
        def shift(dx,dy): m=Msh.copy(); m[0,2]+=dx*px_per_world; m[1,2]+=dy*px_per_world; return m
        rest=1-clamp01(lift*1.6)
        if rest>0.01:
            warp_into(frame,sp.sh_contact,shift(3+h*0.12,4+h*0.15),alpha_mul=0.55*op*rest*it.shadow,mode='shadow')
            warp_into(frame,sp.sh_wide,shift(10+h*0.55,14+h*0.7),alpha_mul=0.42*op*rest*it.shadow,mode='shadow')
        if lift>0.005:
            dd=40+lift*260
            warp_into(frame,sp.sh_lift,shift(dd*0.8,dd),alpha_mul=0.45*op*(1-rest*0.7)*it.shadow*(1-lift*0.4),mode='shadow')
    L=level_for(scale); src=sp.levels[min(L,len(sp.levels)-1)]; f=2**min(L,len(sp.levels)-1)
    Fm=np.array([[f,0,0],[0,f,0]])
    Ms=compose(Mi,Fm)
    if it.name=='magnifier': draw_lens(frame,it,Mi)
    # ---- per-object motion blur (shutter 180deg)
    nsub=1
    if it.mode=='over' and t is not None:
        stp=it.state(t-0.5/FPS)
        if stp is not None:
            Mp,_,_,_=item_matrix(it,stp,M,camw)
            c=np.array([[0,0,1],[sp.w,0,1],[0,sp.h,1],[sp.w,sp.h,1]],float)
            disp=np.abs(c@Mi.T-c@Mp.T).max()
            if disp>2.5: nsub=int(min(12,math.ceil(disp/2.5)))+1
    if it.dim!=1.0:
        if not hasattr(sp,'dimmed'): sp.dimmed={}
        key=(it.dim,L)
        if key not in sp.dimmed:
            d=src.copy(); d[:,:,:3]*=it.dim; sp.dimmed[key]=d
        src=sp.dimmed[key]
    if nsub==1:
        warp_into(frame,src,Ms,alpha_mul=op,mode=it.mode)
    else:
        mats=[]
        for k in range(nsub):
            a=k/(nsub-1); sk=tuple(np.array(stp)*(1-a)+np.array(st)*a)
            Mk,_,opk,_=item_matrix(it,sk,M,camw); mats.append((compose(Mk,Fm),opk))
        h,w=src.shape[:2]; P=np.array([[0,0,1],[w,0,1],[0,h,1],[w,h,1]],float)
        allp=np.vstack([P@m.T for m,_ in mats])
        x0=int(max(0,allp[:,0].min()-2)); x1=int(min(OW,allp[:,0].max()+2)); y0=int(max(0,allp[:,1].min()-2)); y1=int(min(OH,allp[:,1].max()+2))
        if x1>x0 and y1>y0:
            acc=np.zeros((y1-y0,x1-x0,4),np.float32)
            for m,opk in mats:
                mr=m.copy(); mr[0,2]-=x0; mr[1,2]-=y0
                acc+=cv2.warpAffine(src,mr,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)*opk
            acc/=nsub
            roi=frame[y0:y1,x0:x1]; roi[:]=roi*(1-acc[:,:,3:4])+acc[:,:,:3]
    if it is phone:
        scr=phone_screen(t)
        if scr is not None:
            x0,y0=SCR[0],SCR[1]
            Mscr=compose(Mi,np.array([[1,0,x0],[0,1,y0]]))
            warp_into(frame,scr,Mscr,alpha_mul=op)
def draw_lens(frame,it,Mi):
    cx,cy,r=MAG
    p=Mi@np.array([cx,cy,1.0]); R=r*math.sqrt(abs(np.linalg.det(Mi[:,:2])))
    if R<4: return
    mag=1.45
    T=np.array([[1/mag,0,p[0]*(1-1/mag)],[0,1/mag,p[1]*(1-1/mag)]])
    x0,y0=int(max(0,p[0]-R-2)),int(max(0,p[1]-R-2)); x1,y1=int(min(OW,p[0]+R+2)),int(min(OH,p[1]+R+2))
    if x1<=x0 or y1<=y0: return
    zoom=cv2.warpAffine(frame,T,(OW,OH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP if False else cv2.INTER_LINEAR)
    # warpAffine with T maps src->dst; we want dst(p)=src(c+(p-c)/mag) => use inverse map
    zoom=cv2.warpAffine(frame,T,(OW,OH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    m=np.zeros((OH,OW),np.float32); cv2.circle(m,(int(p[0]),int(p[1])),int(R*0.97),1,-1,cv2.LINE_AA)
    m=cv2.GaussianBlur(m[y0:y1,x0:x1],(0,0),2)[...,None]
    roi=frame[y0:y1,x0:x1]; roi[:]=roi*(1-m)+zoom[y0:y1,x0:x1]*1.04*m
def stroke_screen(pts,M):
    P=np.hstack([pts,np.ones((len(pts),1))])@M.T; return P
def draw_strokes(frame,M,camw,t):
    pxw=OW/camw
    for s in strokes:
        if t<s['t0']: continue
        fadek=1.0
        if 'until' in s:
            fadek=1-ss((t-s['until'])/0.45)
            if fadek<=0.01: continue
        u=clamp01((t-s['t0'])/(s['t1']-s['t0'])); u=1-(1-u)**2
        pts=s['pts']; n=max(2,int(len(pts)*u)); P=stroke_screen(pts[:n],M)
        x0,y0=P.min(0)-40; x1,y1=P.max(0)+40
        if x1<0 or y1<0 or x0>OW or y0>OH: continue
        m=np.zeros((OH,OW),np.uint8)
        wpx=max(1,int(s['w']*pxw))
        cv2.polylines(m,[np.round(P*8).astype(np.int32)],False,255,wpx,cv2.LINE_AA,shift=3)
        a=(m.astype(np.float32)/255*0.88*fadek)[...,None]
        col=np.array(s['col'],np.float32)
        frame[:]=frame*(1-a)+(col*0.85+frame*col*0.5)*a   # red pen ink
def bez(p0,p1,sag,n=60):
    p0=np.array(p0,float); p1=np.array(p1,float); mid=(p0+p1)/2+np.array([0,sag])
    t=np.linspace(0,1,n)[:,None]; return (1-t)**2*p0+2*(1-t)*t*mid+t**2*p1
PIN=None
def draw_threads(frame,M,camw,t):
    pxw=OW/camw
    for th in threads:
        if t<th['t0']: continue
        u=clamp01((t-th['t0'])/(th['t1']-th['t0'])); u=smoother(u)
        sag=th['sag']*(0.4+0.6*u)
        pts=bez(th['p0'],th['p1'],sag); n=max(2,int(len(pts)*u))
        P=stroke_screen(pts[:n],M)
        w=max(1,int(5*pxw))
        for off,col,al,ww in [((7,10),(0.02,0.02,0.03),0.35,w+2),((3,4),(0.02,0.02,0.03),0.4,w),((0,0),(0.48,0.2,0.21),1.0,w),((-1,-1),(0.7,0.42,0.42),0.35,max(1,w//3))]:
            m=np.zeros((OH,OW),np.uint8)
            Q=P+np.array(off)*pxw
            cv2.polylines(m,[np.round(Q*8).astype(np.int32)],False,255,ww,cv2.LINE_AA,shift=3)
            a=(m.astype(np.float32)/255*al)[...,None]
            frame[:]=frame*(1-a)+np.array(col,np.float32)*a
def draw_pins(frame,M,camw,t):
    global PIN
    if PIN is None: PIN=spr('pin')
    for (p,t0) in pins:
        if t<t0-0.05: continue
        u=clamp01((t-t0+0.05)/0.25)
        it=Item(PIN,p[0],p[1],w=54*(1+0.6*(1-smoother(u))),z=99,height=30)
        st=(p[0],p[1],0,it.scale,0,smoother(u)); draw_item(frame,it,st,M,camw,None)
def render_frame(fi):
    t=fi/FPS
    cx,cy,w,rot=cam.at(t)
    M=cam_matrix(cx,cy,w,rot)
    frame=np.empty((OH,OW,3),np.float32)
    draw_desk(frame,M)
    vis=[]
    for it in items:
        st=it.state(t)
        if st is None: continue
        vis.append((it.z+ (st[4]*5),it,st))
    vis.sort(key=lambda v:v[0])
    for z,it,st in vis:
        draw_item(frame,it,st,M,w,t)
    draw_strokes(frame,M,w,t)
    draw_threads(frame,M,w,t)
    draw_pins(frame,M,w,t)
    # ---- lens: depth of field at frame edges
    small=cv2.resize(frame,(OW//4,OH//4),interpolation=cv2.INTER_AREA)
    small=cv2.GaussianBlur(small,(0,0),2.2)
    blur=cv2.resize(small,(OW,OH),interpolation=cv2.INTER_LINEAR)
    frame=frame*(1-DOFM*0.9)+blur*DOFM*0.9
    # ---- motion blur from camera movement within shutter (180deg)
    dt=0.5/FPS
    c2=cam.at(t-dt); M2=cam_matrix(*c2)
    D=compose(M,np.linalg.inv(np.vstack([M2,[0,0,1]]))[:2])     # screen(t-dt) -> screen(t)
    corners=np.array([[0,0,1],[OW,0,1],[0,OH,1],[OW,OH,1],[OW/2,OH/2,1]],float)
    disp=np.abs(corners@D.T-corners[:,:2]).max()
    if disp>1.2:
        n=int(min(14,math.ceil(disp/2.0)))+1
        acc=np.zeros_like(frame); I=np.array([[1,0,0],[0,1,0]],float)
        Dinv=np.linalg.inv(np.vstack([D,[0,0,1]]))[:2]
        for k in range(n):
            a=k/(n-1)-0.5
            B=I+(Dinv-I)*a*2*0.5 if a>=0 else I+(D-I)*(-a)*2*0.5
            acc+=cv2.warpAffine(frame,B,(OW,OH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        frame=acc/n
    # ---- cinematic light & grade
    wm=warmth(t)
    beam=vfx.beam_mask(t)
    frame=frame*ATT
    frame+=beam[...,None]*np.array([0.11,0.10,0.085],np.float32)*(0.7+0.3*wm)
    frame+=WARMSPOT*np.array([0.10,0.055,0.01],np.float32)*wm
    DUST.draw(frame,t,(cx,cy),w,beam)
    frame=vfx.bloom(frame)
    frame=vfx.palette_grade(frame,wm)
    warmt=np.array([1.08,1.0,0.84],np.float32); frame=frame*(1+(warmt-1)*wm)
    vfx.light_leak(frame,t,LEAKS)
    frame=vfx.chroma(frame)
    vfx.glitch(frame,t,GLITCH)
    vfx.draw_captions(frame,CAPS,t)
    frame=frame*1.04+0.008
    frame+=GRAIN[fi%len(GRAIN)][...,None]*0.024
    fade=(1.0 if os.environ.get('NOFADEIN') else ss(t/0.5))*(1-ss((t-(DUR-0.8))/0.8))
    frame*=fade
    return (np.clip(frame,0,1)*255+0.5).astype(np.uint8)
def worker_init(): init()
if __name__=='__main__':
    out=sys.argv[1]; t0=float(sys.argv[2]) if len(sys.argv)>2 else 0; t1=float(sys.argv[3]) if len(sys.argv)>3 else DUR
    step=int(sys.argv[4]) if len(sys.argv)>4 else 1
    frames=list(range(int(t0*FPS),int(t1*FPS),step))
    if out.endswith('.png'):
        with Pool(4,initializer=worker_init) as pool:
            for fi,fr in zip(frames,pool.imap(render_frame,frames)):
                Image.fromarray(fr).resize((OW//2,OH//2)).save(out.replace('.png',f'_{fi:05d}.png'))
        sys.exit()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS//step),'-i','-',
        '-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    st=time.time()
    with Pool(4,initializer=worker_init) as pool:
        for i,fr in enumerate(pool.imap(render_frame,frames,chunksize=2)):
            ff.stdin.write(fr.tobytes())
            if i%60==0: print(i,len(frames),f'{time.time()-st:.0f}s',flush=True)
    ff.stdin.close(); ff.wait(); print('done',time.time()-st)
