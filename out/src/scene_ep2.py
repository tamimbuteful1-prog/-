# Episode 2: "the counter-plan" – using cultivation theory for good
import numpy as np, math, random, os
from engine import *
import vfx
DUR=45.0
# phrase times (estimated until the recorded VO arrives; then replace from its pauses)
T=dict(hook=0.0, open=1.0, against=3.0, how=7.6, expose=11.8, aware=17.0, know=18.6, pos=20.0, howmean=21.8,
       c1=23.3, c2=25.6, c3=27.1, c4=29.0, identity=31.0, you=36.2, end=40.0)
items=[]; strokes=[]; threads=[]; pins=[]
def add(*a,**k): it=Item(*a,**k); items.append(it); return it
rng=random.Random(21)
# ---- folder: page underneath, cover on top that swings open
add('ep2_page',1500,1500,w=940,rot=-3,z=2,height=6)
cover=add('ep2_folder',1500,1500,w=1000,rot=-3,z=3,height=8)
def open_cover(t,x,y,rot,sc,lift,op):
    e=smoother((t-T['open'])/0.75)
    x+=-1050*e; y+=60*e; rot+=-14*e; lift=max(lift,0.55*math.sin(math.pi*min(1,e*1.1)))
    return x,y,rot,sc,lift,op
cover.anim=open_cover
add('ep2_stamp_use',1520,1780,w=820,rot=-8,z=6,height=1,t_in=T['open']+1.05,drop='stamp',dur_in=0.35,shadow=0.6)
their=add('ep2_their',2550,1450,w=820,rot=4,z=2,height=2,t_in=T['against']+0.2,drop='slide',dur_in=0.7,from_dx=900,from_dy=-200)
# ---- plan sheet
add('ep2_plan',2600,3300,w=2300,rot=1,z=1,height=2,dim=0.8)
add('ep2_repeat',2600,3300,w=760,rot=-3,z=4,height=2,t_in=T['expose']+0.6,drop='pop',dur_in=0.45,t_out=T['identity'],out='fade',dur_out=0.4)
for k,(nm,dx,dy,r) in enumerate([('ep2_t1',-560,-330,-8),('ep2_t2',0,-470,4),('ep2_t3',560,-330,7)]):
    add(nm,2600+dx,3300+dy,w=420,rot=r,z=4.2,height=2,t_in=[T['aware'],T['know'],T['pos']][k],drop='pop',dur_in=0.4,t_out=T['identity'],out='fade',dur_out=0.5)
P={'c1':(1800,2850),'c2':(3400,2850),'c3':(1800,3800),'c4':(3400,3800)}
cards={}
for i,k in enumerate(['c1','c2','c3','c4']):
    x,y=P[k]; cards[k]=add('ep2_'+k,x,y,w=700,rot=rng.uniform(-6,6),z=5+i*0.01,height=2,t_in=T[k]+0.15,drop='drop',dur_in=0.55)
add('ep2_identity',2600,3420,w=760,rot=-2,z=6,height=2,t_in=T['identity']+0.2,drop='pop',dur_in=0.45)
add('ep2_stamp_ok',3150,2500,w=460,rot=-12,z=7,height=1,t_in=T['you']+1.3,drop='stamp',dur_in=0.35,shadow=0.6)
# ---- end cards
add('end_initiative',2050,5150,w=820,rot=-3,z=8,height=2,t_in=T['end']+0.1,drop='drop',dur_in=0.6)
add('end_qr',2910,5200,w=700,rot=4,z=8.1,height=2,t_in=T['end']+0.55,drop='drop',dur_in=0.6)
# ---- desk props (light)
for nm,x,y,w,r,h in [('coffee',700,900,560,12,60),('glasses',2900,700,760,-10,22),('laptop',650,2600,1000,-8,20),
                     ('magnifier',4050,3300,600,-25,60),('notebook',800,4300,800,6,30),('pocketwatch',4000,4500,600,15,25),
                     ('scrap3',3700,1800,460,-14,2),('scrap6',1000,5700,460,10,2),('polaroid',3600,6000,820,-6,40)]:
    add(nm,x,y,w=w,rot=r,z=0.6,height=h,dim=0.85)
FOCAL=list(items)
# ---- pen strokes
def line_pts(p0,p1,n=30,bow=0.0):
    p0=np.array(p0,float);p1=np.array(p1,float);t=np.linspace(0,1,n)[:,None]
    d=p1-p0; nrm=np.array([-d[1],d[0]])/max(1e-6,np.hypot(*d)); return p0+d*t+nrm*np.sin(np.pi*t)*bow
def ellipse_pts(cx,cy,rx,ry,rot=0,turns=1.12,n=120,seed=1,jit=0.03):
    r=random.Random(seed); pts=[]; a0=r.uniform(0,6.28); th=math.radians(rot)
    for i in range(n):
        a=a0+2*math.pi*turns*i/(n-1); k=1+jit*math.sin(a*2.3+seed)+0.04*i/n
        x=rx*k*math.cos(a); y=ry*k*math.sin(a); pts.append((cx+x*math.cos(th)-y*math.sin(th),cy+x*math.sin(th)+y*math.cos(th)))
    return np.array(pts)
def qmark(cx,cy,s):
    a=np.linspace(math.pi*1.05,math.pi*2.45,40); arc=np.stack([cx+s*0.45*np.cos(a),cy-s*0.35+s*0.38*np.sin(a)],1)
    tail=line_pts(arc[-1],(cx,cy+s*0.25),12,0); return np.vstack([arc,tail])
RED=(0xB5/255,0x3A/255,0x3A/255)
strokes+=[dict(pts=line_pts((2330,1560),(2780,1555),24,-6),t0=T['against']+2.9,t1=T['against']+3.4,col=RED,w=16),
          dict(pts=line_pts((2330,1600),(2780,1510),24,4),t0=T['against']+3.4,t1=T['against']+3.8,col=RED,w=16),
          dict(pts=qmark(2600,3300,420),t0=T['how']+1.2,t1=T['how']+2.2,col=RED,w=18,until=T['expose']+0.3),
          dict(pts=ellipse_pts(2600,3300,470,190,seed=3),t0=T['expose']+2.0,t1=T['expose']+2.8,col=RED,w=12,until=T['identity'])]
for k,(x,y) in P.items():   # four arrows from the centre
    c=np.array([2600,3300.]); v=np.array([x,y])-c; p0=c+v*0.32; p1=c+v*0.62
    nrm=np.array([-v[1],v[0]])/np.hypot(*v)
    head=np.vstack([p1-v/np.hypot(*v)*70+nrm*45,p1,p1-v/np.hypot(*v)*70-nrm*45])
    i=list(P).index(k); t0=T['howmean']+0.15+i*0.2
    strokes.append(dict(pts=np.vstack([line_pts(p0,p1,16,20),head]),t0=t0,t1=t0+0.3,col=RED,w=12))
def thread(p0,p1,t0,t1,sag=120): threads.append(dict(p0=p0,p1=p1,t0=t0,t1=t1,sag=sag)); pins.extend([(p0,t0),(p1,t1)])
for i,k in enumerate(['c1','c2','c3','c4']):
    x,y=P[k]; thread((x,y-230),(2600+(x-2600)*0.25,3420+(y-3300)*0.3),T['identity']+0.8+i*0.4,T['identity']+1.4+i*0.4,90)
# ---- shots (start, end, x, y, w, rot, push, dx, dy)
SH=[(0.0,0.95,1500,1500,1250,-3,0.92,0,0),
    (1.05,2.8,1500,1560,1250,-3,0.9,0,0),
    (3.1,7.3,2300,1500,1500,2,0.9,120,0),
    (7.7,11.5,2600,3300,1450,1,0.9,0,0),
    (11.9,16.8,2600,3300,1200,0,0.9,0,0),
    (17.0,21.5,2600,3200,1650,1,0.95,0,0),
    (21.9,23.1,2600,3300,1550,0,0.95,0,0),
    (23.4,25.4,1800,2850,1150,-2,0.95,0,0),
    (25.7,26.9,3400,2850,1150,2,0.95,0,0),
    (27.2,28.8,1800,3800,1150,-2,0.95,0,0),
    (29.1,30.6,3400,3800,1150,2,0.95,0,0),
    (31.1,35.8,2600,3300,2400,0,1.0,0,0),
    (36.3,39.6,2700,3700,1750,-1,0.94,0,0),
    (40.3,45.0,2480,5170,1600,-1,0.9,0,0)]
class GlideCamera:
    def __init__(s,shots):
        K=[]
        for (a,b,x,y,w,r,push,dx,dy) in shots:
            d=b-a; ta=a+min(0.35,0.22*d); tb=b-min(0.3,0.15*d)
            for tt,e in ((ta,0.0),(tb,1.0)): K.append((tt,x+dx*e,y+dy*e,math.log(w)+math.log(push)*e,r+0.6*e))
        s.K=np.array(K)
    def at(s,t):
        K=s.K; ts=K[:,0]
        if t<=ts[0]: v=K[0,1:].copy()
        elif t>=ts[-1]: v=K[-1,1:].copy()
        else:
            i=np.searchsorted(ts,t)-1; t0,t1=ts[i],ts[i+1]; u=(t-t0)/(t1-t0)
            def tan(j):
                if j<=0 or j>=len(K)-1: return np.zeros(4)
                return (K[j+1,1:]-K[j-1,1:])/(K[j+1,0]-K[j-1,0])
            p0,p1=K[i,1:],K[i+1,1:]; m0=tan(i)*(t1-t0); m1=tan(i+1)*(t1-t0)
            for k in (2,3):
                lo,hi=min(p0[k],p1[k]),max(p0[k],p1[k])
                if hi-lo<1e-6: m0[k]=m1[k]=0
                else: m0[k]=np.clip(m0[k],-(hi-lo)*2,(hi-lo)*2); m1[k]=np.clip(m1[k],-(hi-lo)*2,(hi-lo)*2)
            h00=2*u**3-3*u**2+1; h10=u**3-2*u**2+u; h01=-2*u**3+3*u**2; h11=u**3-u**2
            v=h00*p0+h10*m0+h01*p1+h11*m1
            for k in (2,3): v[k]=min(max(v[k],min(p0[k],p1[k])),max(p0[k],p1[k]))
        x,y,lw,r=v
        x+=2.0*math.sin(t*0.61+1.3)+1.0*math.sin(t*1.27); y+=1.8*math.sin(t*0.47+0.4)+1.0*math.sin(t*1.01+2); r+=0.08*math.sin(t*0.43+0.9)
        return x,y,math.exp(lw),r
cam=GlideCamera(SH)
def warmth(t): return 0.55*ss((t-T['c1'])/1.5)*(1-ss((t-T['end']-0.5)/1.5)*0.4)
phone=None
def phone_screen(t): return None
SCR=(0,0,1,1,1); MAG=(376.0,386.0,270.0)
I,R=vfx.I,vfx.R
_C=[(T['hook']+0.1,[I('عرفنا كيف يستخدمونه ضدنا..')]),(T['open']+0.9,[R('الحين '),I('دورنا')]),
    (T['against'],[I('نظرية '),R('الغرس الفكري')]),(T['against']+2.4,[I('يستخدمونها '),R('ضدنا')]),
    (T['how'],[I('كيف '),R('نستفيد إحنا؟')]),(T['expose'],[I('التعرّض المستمر '),R('يشكّل نظرتنا')]),
    (T['aware'],[I('نعزز '),R('الوعي')]),(T['know'],[I('ننشر '),R('المعرفة')]),(T['pos'],[I('نبرز '),R('الإيجابي')]),
    (T['howmean'],[R('كيف يعني؟')]),(T['c1'],[I('قصص نجاح '),R('أبناء وطننا')]),(T['c2'],[I('ترابط '),R('مجتمعنا')]),
    (T['c3'],[I('نسلّط الضوء على '),R('إنجازاتنا')]),(T['c4'],[I('نعرّف العالم '),R('بثقافتنا')]),
    (T['identity'],[I('نعزز قيمنا.. '),R('ونرسّخ هويتنا')]),(T['you'],[I('وأنت '),R('جزء من الخطة')]),
    (T['you']+1.9,[I('انشر شي '),R('يستاهل يتكرر')])]
CAPS=[]
for i,(t0,segs) in enumerate(_C):
    t1=_C[i+1][0]-0.12 if i+1<len(_C) else T['end']-0.1; CAPS.append((t0,min(t1,t0+3.6),segs))
LEAKS=[(T['open']+0.9,vfx.RED,1),(T['c1']-0.3,(230,170,100),-1),(T['identity']+0.4,vfx.WGREY,1),(T['end']-0.2,vfx.RED,-1)]
GLITCH=[]
