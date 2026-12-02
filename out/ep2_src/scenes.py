import sys, os, json
sys.path.insert(0,os.path.dirname(__file__))
from motion import *
# ---------- VO phrase times (estimate; replaced by real VO marks via times.json)
T=dict(l1=0.0,ghars=1.0,enemy=2.2,against=3.3,l2=4.0,us=5.0,right=6.6,l3=7.8,repeat=8.4,view=9.9,l4=11.0,aware=12.2,know=13.5,positive=14.7,
       how=16.2,succ=17.2,bond=19.0,achieve=20.3,culture=21.8,world=22.6,l7=23.4,values=26.0,identity=27.0,end=28.0,DUR=30.0)
tf=os.path.join(os.path.dirname(__file__),'times.json')
if os.path.exists(tf): T.update(json.load(open(tf)))
# ---------- scenes: f(t) -> frame
def s_hook(t):
    fr=base('navy',t,0,0.06,4)
    hits=[T['l1']+0.05,T['ghars']+0.05,T['against']]
    dx,dy=shake(t,hits,22)
    P(fr,'title_0',t,slam(t,T['l1']+0.05),W/2+dx+50,520+dy,w=880,rot=-4)
    P(fr,'title_1',t,slam(t,T['ghars']+0.05),W/2+dx-40,820+dy,w=920,rot=3)
    P(fr,'crowd',t,slide(t,T['enemy'],0,900),W/2+dx,1300+dy,w=940,rot=-2)
    a=pop(t,T['enemy']+0.35,0.45)
    if a: a['rot']=(1-clamp((t-T['enemy']-0.35)/0.45))*-180; P(fr,'crosshair',t,a,W/2+dx,1300+dy,w=560,shadow=0.3)
    P(fr,'st_against',t,slam(t,T['against']),W/2+dx+40,1660+dy,w=760,rot=-8,shadow=0.4)
    return fr
def s_us(t):
    fr=base('ivory',t,T['l2'],0.05,4)
    dx,dy=shake(t,[T['right']],16)
    P(fr,'qmark',t,pop(t,T['l2']+0.1,0.4),W/2+dx,620+dy,w=380,rot=6)
    P(fr,'kw_us',t,slide(t,T['us'],-900,0),W/2-120+dx,1100+dy,w=520,rot=-4)
    P(fr,'arrow',t,slide(t,T['us']+0.45,900,0),W/2+230+dx,1110+dy,w=330,rot=180)
    P(fr,'st_forus',t,slam(t,T['right']),W/2+dx,1450+dy,w=720,rot=5,shadow=0.35)
    return fr
def s_repeat(t):
    fr=base('navy',t,T['l3'],0.08,3.2)
    dx,dy=shake(t,[T['repeat']],14)
    r=random.Random(3)
    for i in range(9):
        t0=T['l3']+0.08+i*0.16; x=W/2+r.uniform(-260,260); y=700+r.uniform(-280,420)
        P(fr,'post',t,pop(t,t0,0.25),x+dx,y+dy,w=470,rot=r.uniform(-16,16))
    P(fr,'kw_repeat',t,slam(t,T['repeat']),W/2+dx,420+dy,w=640,rot=-3)
    # the glasses: everything is seen through them
    a=None
    if t>=T['view']-0.3:
        u=clamp((t-(T['view']-0.3))/0.35); e=expo_out(u); a=dict(scale=3.2-2.2*e,op=clamp(u*3),lift=(1-e))
    P(fr,'ph_glasses',t,a,W/2+dx,1180+dy,w=880,rot=-4)
    P(fr,'kw_view',t,pop(t,T['view']+0.35,0.3),W/2+dx,1500+dy,w=640,rot=3)
    return fr
def s_tools(t):
    # three quick beats with internal whips
    beats=[(T['l4'],'char','ph_magnifier',560,'kw_awareness',T['aware']),(T['know']-0.15,'navy','ph_notebook',700,'kw_knowledge',T['know']),
           (T['positive']-0.15,'char','ic_plus',420,'kw_positive',T['positive'])]
    def beat(i,tt):
        t0,b,obj,ow,kw,tk=beats[i]
        fr=base(b,tt,t0,0.07,1.6); dx,dy=shake(tt,[tk],12)
        if i==0:   # "نقدر نوظّف هالتأثير": arrow swings in first
            P(fr,'arrow',tt,slide(tt,t0+0.05,-900,0),W/2+dx,520+dy,w=460,rot=-20)
        P(fr,obj,tt,pop(tt,max(t0+0.05,tk-0.35),0.35),W/2+dx,950+dy,w=ow,rot=[-8,5,0][i])
        P(fr,kw,tt,slam(tt,tk),W/2+dx,1460+dy,w=620,rot=[-3,3,-2][i])
        return fr
    i=0 if t<beats[1][0] else (1 if t<beats[2][0] else 2)
    # internal whip between beats
    for j in (1,2):
        tb=beats[j][0]
        if tb-0.12<=t<tb+0.12: return whip(lambda x:beat(j-1,x),lambda x:beat(j,x),t,tb-0.12,0.24,dir=1)
    return beat(i,t)
def s_how(t):
    fr=base('red',t,T['how'],0.1,1.0); dx,dy=shake(t,[T['how']+0.05],26)
    P(fr,'kw_how',t,slam(t,T['how']+0.05,0.2),W/2+dx,H/2+dy,w=900,rot=-4,shadow=0.4)
    return fr
def s_succ(t):
    fr=base('ivory',t,T['succ'],0.07,1.8); dx,dy=shake(t,[T['succ']+0.5],12)
    P(fr,'ph_laptop',t,slide(t,T['succ'],0,1000),W/2+dx,820+dy,w=820,rot=-6)
    P(fr,'ic_chart',t,pop(t,T['succ']+0.3,0.3),W/2+250+dx,1180+dy,w=340,rot=6)
    P(fr,'ic_star',t,pop(t,T['succ']+0.7,0.3),W/2-300+dx,480+dy,w=230,rot=-10)
    P(fr,'kw_success',t,slam(t,T['succ']+0.5),W/2-60+dx,1480+dy,w=700,rot=-3)
    return fr
def s_bond(t):
    fr=base('navy',t,T['bond'],0.08,1.3); dx,dy=shake(t,[T['bond']+0.35],12)
    P(fr,'community',t,pop(t,T['bond']+0.02,0.32),W/2+dx,860+dy,w=760,rot=3)
    P(fr,'kw_bond',t,slam(t,T['bond']+0.35),W/2+dx,1470+dy,w=640,rot=-4)
    return fr
def s_achieve(t):
    fr=base('grey',t,T['achieve'],0.08,1.5); dx,dy=shake(t,[T['achieve']+0.4],12)
    P(fr,'ph_polaroid',t,slide(t,T['achieve'],-1000,0),W/2+dx,860+dy,w=860,rot=-5)
    P(fr,'ic_star',t,pop(t,T['achieve']+0.25,0.3),W/2+330+dx,500+dy,w=260,rot=12)
    P(fr,'kw_achieve',t,slam(t,T['achieve']+0.4),W/2+dx,1460+dy,w=700,rot=3)
    return fr
def s_culture(t):
    fr=base('char',t,T['culture'],0.08,1.6); dx,dy=shake(t,[T['culture']+0.35,T['world']+0.1],12)
    P(fr,'ph_notebook',t,pop(t,T['culture']+0.02,0.32),W/2-60+dx,820+dy,w=700,rot=-6)
    P(fr,'ph_coffee',t,slide(t,T['culture']+0.2,900,0),W/2+300+dx,1130+dy,w=380,rot=10)
    P(fr,'kw_culture',t,slam(t,T['culture']+0.35),W/2-40+dx,1430+dy,w=640,rot=-3)
    P(fr,'ic_globe',t,pop(t,T['world'],0.3),W/2-300+dx,420+dy,w=300,rot=-8)
    P(fr,'kw_world',t,pop(t,T['world']+0.12,0.3),W/2+170+dx,1640+dy,w=420,rot=4)
    return fr
def s_identity(t):
    fr=base('navy',t,T['l7'],0.04,4.6)
    hits=[T['values'],T['identity']]; dx,dy=shake(t,hits,16)
    # the four examples gather as small stickers around the centre and get tied with red thread
    spots=[('ph_laptop',300,500,440,-8),('community',790,520,360,6),('ph_polaroid',290,1380,440,5),('ph_notebook',790,1390,400,-6)]
    C=(W/2,940)
    for i,(n,x,y,w,r_) in enumerate(spots):
        t0=T['l7']+0.1+i*0.18
        a=slide(t,t0,(x-C[0])*-1.2,(y-C[1])*-1.2,0.4)
        P(fr,n,t,a,x+dx,y+dy,w=w,rot=r_)
        thread(fr,(x+dx,y+dy),(C[0]+dx,C[1]+dy),clamp((t-t0-0.5)/0.5))
    P(fr,'kw_values',t,slam(t,T['values']),W/2+dx,840+dy,w=480,rot=-4)
    P(fr,'kw_identity',t,slam(t,T['identity']),W/2+dx,1040+dy,w=620,rot=3,shadow=0.5)
    return fr
def s_end(t):
    fr=base('navy',t,T['end'],0.04,2)
    P(fr,'end_title',t,pop(t,T['end']+0.1,0.35),W/2,640,w=1000,rot=-2)
    P(fr,'end_qr',t,pop(t,T['end']+0.35,0.35),W/2,1150,w=560,rot=3)
    return fr
# ---------- transitions
def whip(A,B,t,t0,d,dir=1):
    u=clamp((t-t0)/d); e=ss(u)
    a=A(t) if e<0.5 else None; b=B(t) if e>=0.5 else None
    fr=a if a is not None else b
    off=int(dir*W*(e if e<0.5 else e-1)*1.0)
    fr=np.roll(fr,-off,axis=1)
    k=int(1+abs(math.sin(math.pi*u))*120)
    return cv2.blur(fr,(k,1))
def push_up(A,B,t,t0,d):
    u=clamp((t-t0)/d); e=ss(u); a=A(t); b=B(t); o=int(H*e)
    fr=np.vstack([a[o:],b[:o]]) if o>0 else a
    k=int(1+math.sin(math.pi*u)*90); return cv2.blur(fr,(1,k))
def zoom(A,B,t,t0,d):
    u=clamp((t-t0)/d); src=A(t) if u<0.5 else B(t)
    z=1+2.2*u if u<0.5 else 1+2.2*(1-u)*0.6
    M=np.array([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]],np.float32)
    fr=cv2.warpAffine(src,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    s=math.sin(math.pi*u); acc=fr.copy()
    for j in range(1,6):
        sc=1-0.03*s*j; Mz=np.array([[sc,0,W/2*(1-sc)],[0,sc,H/2*(1-sc)]],np.float32); acc+=cv2.warpAffine(fr,Mz,(W,H),borderMode=cv2.BORDER_REFLECT)
    return acc/6
_tear={}
def tear(A,B,t,t0,d):
    u=clamp((t-t0)/d); e=expo_out(u); a=A(t); b=B(t)
    if 'm' not in _tear:
        r=random.Random(9); xs=np.arange(W); prof=np.zeros(W)
        y=0
        for x in range(W): y+=r.uniform(-6,6); y*=0.97; prof[x]=y
        _tear['p']=prof
    prof=_tear['p']; yy=np.arange(H)[:,None]
    edge=H*(1-e)*1.15-60+prof[None,:]+(np.arange(W)[None,:]-W/2)*0.18
    m=(yy>edge).astype(np.float32)
    fib=((yy>edge-10)&(yy<=edge)).astype(np.float32)[...,None]
    m=m[...,None]
    fr=a*(1-m)+b*m; fr=fr*(1-fib)+IVORY*fib
    sh=np.clip((edge-yy)/40,0,1); sh=(1-sh)*(yy<edge)*0.35
    return fr*(1-sh[...,None])
def snap(A,B,t,t0,d):
    fr=B(t) if t>=t0+d*0.5 else A(t)
    u=(t-t0)/d; f=math.exp(-abs(u-0.5)*8)*0.25
    return np.clip(fr+f,0,1)
# timeline: (start,end,scene)
SC=[(0,T['l2'],s_hook),(T['l2'],T['l3'],s_us),(T['l3'],T['l4'],s_repeat),(T['l4'],T['how'],s_tools),(T['how'],T['succ'],s_how),
    (T['succ'],T['bond'],s_succ),(T['bond'],T['achieve'],s_bond),(T['achieve'],T['culture'],s_achieve),(T['culture'],T['l7'],s_culture),
    (T['l7'],T['end'],s_identity),(T['end'],T['DUR'],s_end)]
TR=[tear,whip,push_up,zoom,snap,whip,push_up,whip,zoom,tear]   # transition into scene i+1
TD=[0.42,0.26,0.3,0.24,0.14,0.24,0.28,0.24,0.32,0.45]
GR=[cv2.GaussianBlur(np.random.default_rng(i).standard_normal((H,W)).astype(np.float32),(0,0),0.8) for i in range(4)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=(1-0.28*np.clip(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2,0,1))[...,None]
def frame(fi):
    t=fi/FPS
    for i,(a,b,f) in enumerate(SC):
        if i>0:
            d=TD[i-1]; t0=a-d/2
            if t0<=t<a+d/2: fr=TR[i-1](SC[i-1][2],f,t,t0,d); break
        if a<=t<b: fr=f(t); break
    else: fr=SC[-1][2](t)
    fr=fr*VIG+GR[fi%4][...,None]*0.022
    fr*=ss(t/0.15)*(1-ss((t-(T['DUR']-0.4))/0.4))
    return (np.clip(fr,0,1)*255+0.5).astype(np.uint8)
if __name__=='__main__':
    from multiprocessing import Pool
    out=sys.argv[1]; N=int(T['DUR']*FPS)
    if out.endswith('.png'):
        step=int(sys.argv[2]) if len(sys.argv)>2 else 30
        with Pool(4) as p:
            for fi,fr in zip(range(0,N,step),p.imap(frame,range(0,N,step))): Image.fromarray(fr).resize((360,640)).save(out.replace('.png',f'_{fi:04d}.png'))
        sys.exit()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for fr in p.imap(frame,range(N),chunksize=4): ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait(); print('done',out)
