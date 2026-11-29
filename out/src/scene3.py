# v2: phrase-anchored timeline, shot-based camera (enter / hold / exit), dense desk, roaming objects
import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFont
from engine import *
F=S+'fonts/'
def font(n,s): return ImageFont.truetype(F+n,s)
AUDIO='/root/.claude/uploads/a41868e3-2023-548a-adea-5630c7dd912e/7f0ac8eb-________.mp3'
DUR=106.0
# ---------------- phrase times (from VO pauses)
T=dict(hook=0.0, father=2.11, notniqab=3.67, niqab=3.67, gerbner=4.93, ghars=7.4, repeat=8.73, reality=12.4, false=15.01,
 east=17.19, extort=19.50, cost=21.4, family=22.6, girl=23.8, market=26.60, benef=29.79, notwoman=32.74,
 girls=34.08, notright=35.37, gap=37.59, dismantle=39.6, interact=40.88, illogic=44.24, repeat2=48.49, helped=51.23,
 solution=56.16, lives=58.51, dies=60.1, logic=62.21, niqabfree=63.68, crisis=67.48, law=69.74, lawname=72.4,
 rights=74.58, r1=77.4, r2=78.6, r3=79.5, bond=80.81, noext=83.27, reject=86.4, zain=89.60, oath=90.91,
 snaps=95.77, allgirls=97.4, abuy=99.39, abuytag=100.5, end=101.6)
items=[]; strokes=[]; threads=[]; pins=[]
def add(*a,**k): it=Item(*a,**k); items.append(it); return it
rng=random.Random(11)
# ================= focal objects =================
collage=add('collage_fixed',1850,1250,w=1400,rot=-2,z=2,height=6)
add('strip_hashtag',2200,958,w=700,rot=3,z=3,height=2,t_in=0.35,drop='stamp',dur_in=0.4)
fadv=add('father_adv',3050,1950,w=1000,rot=5,z=2,height=3)
add('note_gerbner',1700,2820,w=760,rot=3,z=4,height=2,t_in=T['gerbner']+0.35,drop='pop',dur_in=0.45)
add('filmreel',1000,2560,w=760,rot=-6,z=2,height=30)
add('clapper',2300,2470,w=640,rot=-10,z=2,height=18)
add('lens',1250,3180,w=560,z=3,height=70)
cpos=[(2700,3050),(3150,2900),(2950,3420),(3400,3350),(2600,3600),(3250,3800),(2850,3900),(3550,2750),
      (2450,3250),(3650,3700),(3050,4100),(2400,2800),(3700,3100),(2700,4200)]
for i,(x,y) in enumerate(cpos):
    tin=T['repeat']+0.25+i*0.33 if i<8 else T['reality']+0.1+(i-8)*0.3
    cp=add('msg_father',x,y,w=520,rot=rng.uniform(-14,14),z=6+i*0.01,height=2,t_in=tin,drop='drop',dur_in=0.5,from_dx=rng.uniform(-80,80))
    def part(t,x,y,rot,sc,lift,op,_x0=x,_y0=y):
        # the repeated messages slide aside (left / right) to reveal the rich man in the middle
        e=smoother((t-T['market']-0.1)/0.8)
        if e<=0: return x,y,rot,sc,lift,op
        side=-1 if _x0<2950 else 1
        near=max(0.0,1-abs(_y0-4000)/1500)
        x+=side*(650+250*near)*e; rot+=side*6*e
        lift=max(lift,0.2*math.sin(math.pi*e))
        return x,y,rot,sc,lift,op
    cp.anim=part
add('stamp_false2',3050,3400,w=640,rot=-9,z=8,height=1,t_in=T['false']+0.9,drop='stamp',dur_in=0.35,shadow=0.6,t_out=T['market']+0.1,out='slide',dur_out=0.8,out_dx=950,out_dy=0)
add('bills_pile',1300,4350,w=1050,rot=-8,z=2,height=6,t_in=T['cost']+0.05,drop='drop',dur_in=0.65,from_dy=-400)
add('note_family',1950,4800,w=700,rot=-4,z=3,height=2,t_in=T['family']-0.05,drop='pop',dur_in=0.4)
tf=add('torn_father',1000,5400,w=520,rot=-4,z=3,height=2)
td=add('torn_daughter',1530,5400,w=592,rot=-4,z=3.01,height=2)
def apart(side):
    def f(t,x,y,rot,sc,lift,op):
        e=smoother((t-T['girl']-0.5)/1.6); x+=side*130*e; y+=side*-30*e; rot+=side*9*e; lift=0.3*math.sin(math.pi*clamp01((t-T['girl']-0.5)/0.6))*(1 if 0<t-T['girl']-0.5<0.6 else 0)
        return x,y,rot,sc,lift,op
    return f
tf.anim=apart(-1); td.anim=apart(1)
add('man_money',2950,4000,w=820,rot=6,z=9.5,height=2,t_in=T['market']+0.5,drop='drop',dur_in=0.6)
add('man_seated',1950,5750,w=1150,rot=-3,z=6.5,height=2)
fam=add('family_frame',3150,6650,w=1050,rot=-3,z=2,height=28)
wedge=add('strip_wedge',3190,6640,w=760,rot=-62,z=4,height=3,t_in=T['gap']+0.5,drop='slide',dur_in=1.5,from_dx=900,from_dy=-500,
          t_out=T['zain']+0.25,out='slide',dur_out=1.2,out_dx=-1400,out_dy=600)
phone=add('phone',1050,7450,w=600,rot=-4,z=3,height=14)
add('meyar_board',2050,7350,w=760,rot=5,z=2,height=3)
add('meyar_tweets',2350,8050,w=680,rot=-7,z=2,height=3)
mag=add('magnifier',2400,7700,w=620,rot=-20,z=9,height=60,t_in=T['illogic']+0.1,drop='slide',dur_in=0.8,from_dx=700,from_dy=500)
def mag_anim(t,x,y,rot,sc,lift,op):
    e=smoother((t-T['illogic']-1.0)/2.4); x+=-330*e; y+=-420*e+60*math.sin(e*math.pi); rot+=10*e
    return x,y,rot,sc,lift,op
mag.anim=mag_anim
add('scrap7',1650,7980,w=520,rot=-6,z=5.5,height=2,t_in=T['lives']+0.4,drop='drop',dur_in=0.45)
add('stamp_ignore',1650,7980,w=420,rot=-12,z=6,height=0,t_in=T['dies']+0.15,drop='stamp',dur_in=0.35,mode='multiply',opacity=0.92,shadow=0)
avoid=[(3150,6650,700),(1050,7450,450),(1850,1250,500)]
k=0
while k<26:
    x=rng.uniform(1300,3300); y=rng.uniform(4500,7300)
    if any(math.hypot(x-ax,y-ay)<r for ax,ay,r in avoid): continue
    add('msg_father',x,y,w=rng.uniform(380,480),rot=rng.uniform(-25,25),z=7+k*0.01,height=2,t_in=T['repeat2']+0.2+k*0.25,drop='drop',dur_in=0.55,
        from_dx=rng.uniform(-150,150),t_out=T['solution']+0.2+rng.uniform(0,0.9),out='fade',dur_out=0.6); k+=1
glasses=add('glasses',1750,9300,w=820,rot=-8,z=3,height=22,t_in=T['logic']+0.05,drop='slide',dur_in=0.8,from_dx=-1100,from_dy=250)
add('polaroid',3000,9150,w=880,rot=7,z=2,height=40)
add('note_now',1150,9950,w=620,rot=-6,z=3,height=2,t_in=T['crisis']+0.2,drop='pop',dur_in=0.4)
add('notebook',2550,10200,w=900,rot=4,z=2,height=30)
add('note_law',2650,9700,w=640,rot=-5,z=5,height=2,t_in=T['lawname']-0.2,drop='pop',dur_in=0.45)
r1=add('right1',3500,10000,w=560,rot=4,z=5,height=2,t_in=T['r1'],drop='pop',dur_in=0.4)
r2=add('right2',3450,10400,w=520,rot=-5,z=5,height=2,t_in=T['r2'],drop='pop',dur_in=0.4)
r3=add('right3',3550,10800,w=520,rot=3,z=5,height=2,t_in=T['r3'],drop='pop',dur_in=0.4)
add('bills_fan',1300,10950,w=980,rot=10,z=2,height=6)
add('stamp_reject',1350,10950,w=460,rot=-10,z=6,height=0,t_in=T['reject'],drop='stamp',dur_in=0.35,mode='multiply',opacity=0.92,shadow=0)
add('note_abuy',3150,7500,w=820,rot=-3,z=5,height=2,t_in=T['abuy']+0.6,drop='pop',dur_in=0.45)
add('end_initiative',2700,5450,w=820,rot=-3,z=8,height=2,t_in=T['end']+0.1,drop='drop',dur_in=0.6)
add('end_qr',3560,5500,w=700,rot=4,z=8.1,height=2,t_in=T['end']+0.55,drop='drop',dur_in=0.6)
FOCAL=list(items)
# ================= dense desk clutter (never on top of focal objects) =================
keep=[]
for it in FOCAL:
    if it.name=='father_adv' and it.t_out<1e8: continue
    r=0.42*max(it.sp.w,it.sp.h)*it.scale
    keep.append((it.x,it.y,r))
pool=['scrap0','scrap3','scrap6','blankpapers','meyar_board2','meyar_board3','evidence',
      'coffee','laptop','polaroid','archive','glasses','pocketwatch','filmreel','notebook','meyar_tweets','scrap3','scrap6','bills_fan']
size={'scrap0':620,'scrap1':640,'scrap2':620,'scrap3':480,'scrap4':480,'scrap5':420,'scrap6':460,'scrap8':400,'blankpapers':900,'meyar_board2':760,
      'meyar_board3':800,'evidence':520,'coffee':560,'laptop':1100,'polaroid':820,'archive':820,'glasses':700,'pocketwatch':640,'filmreel':700,
      'notebook':800,'meyar_tweets':640,'bills_fan':860}
heights={'coffee':60,'laptop':20,'polaroid':40,'glasses':22,'pocketwatch':25,'filmreel':30,'notebook':30,'archive':25,'evidence':12}
import os
placed=[]; tries=0; last=[]
while tries<6000 and os.environ.get('CLUTTER','full')=='full':
    tries+=1
    x=rng.uniform(-150,4700); y=rng.uniform(-200,11900)
    name=rng.choice(pool)
    if name in last: continue
    w=size[name]*rng.uniform(0.85,1.1); r=w*0.42
    if any(math.hypot(x-a,y-b)<(rr+r)*0.78 for a,b,rr in keep): continue
    if any(math.hypot(x-a,y-b)<(rr+r)*0.92 for a,b,rr in placed): continue
    placed.append((x,y,r)); last=(last+[name])[-6:]
    white=name.startswith('scrap') or name=='blankpapers'
    add(name,x,y,w=w,rot=rng.uniform(-30,30),z=0.5+rng.random()*0.3,height=heights.get(name,2),dim=0.62 if white else 0.8)
# ================= shots: (start, end, x, y, w, rot, push(=end w factor), dx, dy)
SH=[
 (0.0, 0.3, 1850,1300, 760, 3, 1.0, 0,0),         # match-cut from the intro: the niqab drawing
 (1.2, 1.95,1950,1220,1350, 4, 0.95, 0,0),        # in my opinion.. the niqab hashtag
 (2.2, 3.5, 3050,1900,1100,-1, 0.93, 0,0),        # targets the father
 (3.75,4.75,2500,1600,1250, 1, 0.96, -150,-80),   # .. not the niqab
 (5.25,8.55,1700,2800,1150, 2, 0.88, 40,0),       # gerbner
 (9.05,12.1,3000,3300,1450,-2, 1.12, 0,40),       # copies dropping
 (12.6,14.8,3050,3400,1700,-1, 1.06, 0,0),        # reality
 (15.3,16.9,3050,3400,1150,-3, 0.92, 0,0),        # stamp false
 (17.4,19.3,3500,3500,1500, 0, 1.0, -1800,600),   # east -> west sweep
 (19.65,21.3,1450,4500,1350,3, 0.92, 0,0),        # extort
 (21.5,22.5,1350,4380,1350,2, 0.95, 0,0),         # cost of living (bills)
 (22.75,23.7,1950,4800,1100,0, 0.94, 0,0),        # 'the family' crossed out
 (23.95,26.2,1270,5420,1300,-2,0.93, 0,0),        # torn father/daughter photo
 (26.8,29.5,2900,4050,1250,-3, 0.90, 0,0),        # market (man money)
 (29.95,32.45,1950,5600,1150,1, 0.82, 0,0),       # beneficiary
 (32.8,33.7,1950,5650,1700,1, 1.08, 0,0),         # not the woman
 (34.25,35.2,3150,6650,1250,-2,0.94, 0,0),        # girls, attention
 (35.45,37.4,3150,6650,1300,-2,0.93, 0,0),
 (37.7,40.7,3170,6650,1150,-3, 0.86, 0,0),        # gap
 (41.05,44.1,1080,7400,1050,-2,0.88, 0,0),        # phone interaction
 (44.45,48.3,2050,7400,1300,4, 0.92, 0,-80),      # magnifier
 (48.8,51.1,2300,5900,1900,0, 1.04, 0,0),         # repetition
 (51.2,55.6,2300,5900,2050,-1,0.95, 0,-150),
 (56.4,58.3,1100,7480,1150,-2,0.90, 0,0),         # ignore: phone
 (58.65,61.6,1350,7700,1300,-2,0.92, 0,0),        # stamp ignore
 (62.3,63.55,1750,9300,1200,3, 0.94, 0,0),        # think logically (glasses slide in)
 (63.85,67.3,2950,9150,1300,4, 0.88, 0,0),        # since forever (polaroid)
 (67.65,69.6,1180,9950,1100,-3,0.88, 0,0),        # crisis (watch)
 (69.9,74.4,2550,10050,1250,2, 0.84, 0,0),        # law
 (74.75,80.6,3450,10400,1450,0,0.90, 0,0),        # rights
 (80.95,83.1,3050,10300,1600,0,1.04, 0,0),        # bonded
 (83.45,89.3,1350,10900,1250,-4,0.86, 0,0),       # no exploitation
 (89.75,90.9,3150,6680,1400,-1,0.95, 0,0),        # ya zain abuy
 (90.95,95.6,3150,6650,1250,-2,0.76, 0,0),
 (95.9,97.35,1080,7420,1050,-2,0.94, 0,0),        # snaps
 (97.6,99.2,2600,7050,1700,0, 1.05, 0,0),         # all Saudi girls
 (99.5,101.3,3150,7450,1150,-2,0.92, 0,0),        # #abuy_hayati
 (102.1,106.0,3150,5560,1700,-1,0.88, 0,0),       # end
]
# emphasis punches (time, strength)
PUNCH_OLD=[(0.4,0.07),(2.15,0.10),(3.7,0.08),(T['ghars'],0.06),(T['false']+0.9,0.10),(T['cost']+0.6,0.07),(T['market']+1.05,0.06),
       (T['girls'],0.08),(T['interact']+0.1,0.07),(T['dies']+0.15,0.09),(T['reject'],0.09),(T['zain'],0.06),(T['abuytag'],0.07),(T['end']+0.7,0.05)]
class ShotCamera:
    def __init__(s,shots): s.sh=shots
    def shot_state(s,i,t):
        a,b,x,y,w,r,push,dx,dy=s.sh[i]; u=clamp01((t-a)/(b-a)); e=u*0.6+0.4*ss(u)   # near-linear slow drift
        return np.array([x+dx*e,y+dy*e,math.log(w)+math.log(push)*e,r+0.6*e])
    def shot_vel(s,i):
        a,b,x,y,w,r,push,dx,dy=s.sh[i]; d=b-a
        return np.array([dx/d,dy/d,math.log(push)/d,0.6/d])*0.6
    def at(s,t):
        sh=s.sh; n=len(sh)
        if t<=sh[0][0]: v=s.shot_state(0,sh[0][0])
        elif t>=sh[-1][1]: v=s.shot_state(n-1,sh[-1][1])
        else:
            v=None
            for i in range(n):
                if sh[i][0]<=t<=sh[i][1]: v=s.shot_state(i,t); break
                if i<n-1 and sh[i][1]<t<sh[i+1][0]:
                    t0,t1=sh[i][1],sh[i+1][0]; d=t1-t0; u=(t-t0)/d
                    p0=s.shot_state(i,t0); p1=s.shot_state(i+1,t1); m0=s.shot_vel(i)*d; m1=s.shot_vel(i+1)*d
                    # eased hermite (SaaS-like: fast middle, soft ends)
                    h00=2*u**3-3*u**2+1; h10=u**3-2*u**2+u; h01=-2*u**3+3*u**2; h11=u**3-u**2
                    v=h00*p0+h10*m0+h01*p1+h11*m1
                    dist=math.hypot(p1[0]-p0[0],p1[1]-p0[1])/math.exp((p0[2]+p1[2])/2)
                    lift=min(0.45,0.12+0.18*dist)            # the camera rises a little while travelling
                    v[2]+=lift*math.sin(math.pi*u)**2
                    break
        x,y,lw,r=v
        for (tp,st) in PUNCH:
            d=t-tp
            if -0.12<d<0.9:
                p=ss((d+0.12)/0.12) if d<0 else math.exp(-d*4.5)
                lw-=st*p
        x+=2.5*math.sin(t*0.71+1.3)+1.3*math.sin(t*1.37); y+=2.2*math.sin(t*0.53+0.4)+1.2*math.sin(t*1.11+2)
        r+=0.1*math.sin(t*0.43+0.9)
        return x,y,math.exp(lw),r
PUNCH=[]
class GlideCamera:
    # one continuous camera move: catmull-rom through approach/leave keys of every shot; zoom is monotone between keys (never pops out while travelling)
    def __init__(s,shots):
        K=[]
        for (a,b,x,y,w,r,push,dx,dy) in shots:
            d=b-a; ta=a+min(0.35,0.22*d); tb=b-min(0.3,0.15*d)
            for tt,e in ((ta,0.0),(tb,1.0)):
                K.append((tt,x+dx*e,y+dy*e,math.log(w)+math.log(push)*e,r+0.6*e))
        s.K=np.array(K)
    def at(s,t):
        K=s.K; ts=K[:,0]
        if t<=ts[0]: v=K[0,1:].copy()
        elif t>=ts[-1]: v=K[-1,1:].copy()
        else:
            i=np.searchsorted(ts,t)-1; t0,t1=ts[i],ts[i+1]; u=(t-t0)/(t1-t0)
            def tan(j):
                if j<=0 or j>=len(K)-1: return np.zeros(4)
                m=(K[j+1,1:]-K[j-1,1:])/(K[j+1,0]-K[j-1,0]); return m
            p0,p1=K[i,1:],K[i+1,1:]; m0=tan(i)*(t1-t0); m1=tan(i+1)*(t1-t0)
            # zoom & rotation: no overshoot -> clamp tangents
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
# ================= roaming objects: slide into the edge of each shot, slide out as we leave =================
ROAM=['glasses','scrap5','coffee','scrap8','scrap4','scrap0']
corners=[(-0.36,0.36),(0.36,-0.33),(0.36,0.38),(-0.36,-0.34)]
for i,(a,b,x,y,w,r,push,dx,dy) in enumerate(SH):
    if b-a<2.0 or w>2500: continue
    for j in range(1):
        name=ROAM[(i*2+j)%len(ROAM)]
        cxf,cyf=corners[(i+j*2)%4]; h=w*16/9
        tx=x+dx*0.3+cxf*w; ty=y+dy*0.3+cyf*h*0.85
        if any(math.hypot(tx-f.x,ty-f.y)<0.42*max(f.sp.w,f.sp.h)*f.scale+250 for f in FOCAL if f.t_out>1e8): continue
        outv=np.array([cxf,cyf])/np.hypot(cxf,cyf)
        fx,fy=outv*w*0.9
        add(name,tx,ty,w=size.get(name,600)*0.95,rot=rng.uniform(-25,25),z=5.8+j*0.01,height=heights.get(name,2),
            t_in=a+0.12+j*0.35,drop='slide',dur_in=0.6,from_dx=fx,from_dy=fy,
            t_out=b-0.5+j*0.1,out='slide',dur_out=0.55,out_dx=fx*1.1,out_dy=fy*1.1,dim=0.85)
# ================= pen strokes & threads =================
def ellipse_pts(cx,cy,rx,ry,rot=0,turns=1.12,n=120,seed=1,jit=0.03):
    r=random.Random(seed); pts=[]; a0=r.uniform(0,6.28); th=math.radians(rot)
    for i in range(n):
        a=a0+2*math.pi*turns*i/(n-1); k=1+jit*math.sin(a*2.3+seed)+0.04*i/n
        x=rx*k*math.cos(a); y=ry*k*math.sin(a)
        pts.append((cx+x*math.cos(th)-y*math.sin(th),cy+x*math.sin(th)+y*math.cos(th)))
    return np.array(pts)
def line_pts(p0,p1,n=30,bow=0.0):
    p0=np.array(p0,float);p1=np.array(p1,float);t=np.linspace(0,1,n)[:,None]
    d=p1-p0; nrm=np.array([-d[1],d[0]])/max(1e-6,np.hypot(*d)); return p0+d*t+nrm*np.sin(np.pi*t)*bow
def check_pts(cx,cy,s):
    return np.vstack([line_pts((cx-s*0.5,cy),(cx-s*0.1,cy+s*0.45),10,s*0.05),line_pts((cx-s*0.1,cy+s*0.45),(cx+s*0.6,cy-s*0.55),14,-s*0.06)])
RED=(0xB5/255,0x3A/255,0x3A/255)
strokes+= [dict(pts=line_pts((1600,1080),(2100,1520),20,25),t0=3.85,t1=4.2,col=RED,w=14),
 dict(pts=line_pts((2100,1080),(1600,1520),20,-25),t0=4.2,t1=4.5,col=RED,w=14),
 dict(pts=ellipse_pts(3070,1880,330,300,seed=2),t0=T['father']+0.25,t1=T['father']+0.85,col=RED,w=10),
 dict(pts=line_pts((1450,2905),(1960,2905),24,-6),t0=T['ghars'],t1=T['ghars']+0.5,col=RED,w=9),
 dict(pts=line_pts((1680,4790),(2240,4770),24,-10),t0=T['family']+0.45,t1=T['family']+0.85,col=RED,w=14),
 
 dict(pts=ellipse_pts(1950,5550,260,230,seed=8),t0=T['benef']+1.0,t1=T['benef']+1.7,col=RED,w=10),
 dict(pts=ellipse_pts(1150,9950,360,230,seed=11),t0=T['crisis']+1.0,t1=T['crisis']+1.6,col=RED,w=10),
 dict(pts=line_pts((2900,7700),(3420,7690),30,-8),t0=T['abuytag']+0.3,t1=T['abuytag']+0.8,col=RED,w=10)]
for r,tt in [(r1,T['r1']),(r2,T['r2']),(r3,T['r3'])]:
    strokes.append(dict(pts=check_pts(r.x-r.sp.w*r.scale*0.5+30,r.y-10,90),t0=tt+0.3,t1=tt+0.6,col=RED,w=11))
def thread(p0,p1,t0,t1,sag=120): threads.append(dict(p0=p0,p1=p1,t0=t0,t1=t1,sag=sag)); pins.extend([(p0,t0),(p1,t1)])
thread((2250,1010),(3020,1700),T['father']+0.05,T['father']+0.6,90)
thread((2800,10150),(3380,9980),T['bond']+0.2,T['bond']+0.8,100)
thread((2800,10300),(3300,10420),T['bond']+0.5,T['bond']+1.1,80)
thread((2800,10450),(3380,10780),T['bond']+0.8,T['bond']+1.4,110)
thread((3150,7300),(3150,6980),T['abuytag']+0.8,T['abuytag']+1.3,40)
def warmth(t): return ss((t-T['zain']-0.1)/1.0)*(1-ss((t-T['end']-0.5)/1.5)*0.5)
# ---------------- phone screen (same look as v1, re-timed)
SCR=(44,38,690,1422,80)
def phone_screen(t):
    x0,y0,x1,y1,rad=SCR; W,H=x1-x0,y1-y0
    if t<40.5: return None
    im=Image.new('RGB',(W,H),(10,12,16)); d=ImageDraw.Draw(im)
    if t<T['snaps']:
        tx=(232,232,228); mu=(120,126,134)
        e=clamp01((t-T['interact'])/6.0)**1.5
        scroll=int(180*e)
        def card(y,big=False):
            d.ellipse((W-110,y+20,W-30,y+100),fill=(70,76,86))
            d.rounded_rectangle((W-360,y+36,W-130,y+58),8,fill=(60,66,76)); d.rounded_rectangle((W-300,y+70,W-130,y+86),8,fill=(46,52,60))
            if big:
                d.text((W-40,y+150),'هاشتاق النقاب',font=font('Cairo-800.ttf',74),fill=tx,anchor='ra')
                d.rounded_rectangle((60,y+270,W-40,y+292),10,fill=(54,60,68)); d.rounded_rectangle((200,y+310,W-40,y+332),10,fill=(54,60,68))
            else:
                for k in range(2): d.rounded_rectangle((60+k*120,y+120+k*36,W-130,y+140+k*36),9,fill=(48,54,62))
        card(150-scroll,big=True)
        vals=[int(30+e*48200),int(12+e*21900),int(80+e*96400)]
        def fmt(v): return f'{v/1000:.1f}K' if v>=1000 else str(v)
        cy=150-scroll+380
        for k,(v,l) in enumerate(zip(vals,['ردود','اقتباسات','إعجاب'])):
            cx=W-60-k*200
            d.text((cx,cy),fmt(v),font=font('Plex-700.ttf',40),fill=tx,anchor='ra'); d.text((cx,cy+50),l,font=font('Plex-500.ttf',28),fill=mu,anchor='ra')
        d.line((40,cy+110,W-40,cy+110),fill=(40,44,52),width=2)
        for k in range(int(2+e*6)): card(cy+130+k*210-int(e*240))
        d.rectangle((0,0,W,120),fill=(10,12,16)); d.text((W/2,70),'المتداول',font=font('Plex-700.ttf',38),fill=tx,anchor='mm')
        img=np.asarray(im).astype(np.float32)/255
        img=img*(1-ss((t-T['solution']-1.2)/0.4))*ss((t-40.5)/0.3)
    else:
        fam_=Image.open(A+'family_frame.png').convert('RGB'); fw,fh=fam_.size
        crop=fam_.crop((int(fw*0.27),int(fh*0.12),int(fw*0.80),int(fh*0.92))); crop=crop.resize((W,int(W*crop.size[1]/crop.size[0])),Image.LANCZOS)
        im.paste(crop,(0,(H-crop.size[1])//2)); d=ImageDraw.Draw(im,'RGBA'); d.rectangle((0,H*0.66,W,H*0.66+96),fill=(0,0,0,140))
        d.text((W/2,H*0.66+48),'يا زين أبوي',font=font('Plex-700.ttf',50),fill=(255,255,255),anchor='mm')
        img=np.asarray(im).astype(np.float32)/255*ss((t-T['snaps'])/0.3)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    img=np.clip(img+(np.clip(1-np.abs((xx/W*0.8+yy/H*0.6)-0.55)/0.18,0,1)*0.06)[...,None],0,1)
    a=np.zeros((H,W),np.float32); cv2.rectangle(a,(rad,0),(W-rad,H),1,-1); cv2.rectangle(a,(0,rad),(W,H-rad),1,-1)
    for (cx,cy) in [(rad,rad),(W-rad,rad),(rad,H-rad),(W-rad,H-rad)]: cv2.circle(a,(cx,cy),rad,1,-1,cv2.LINE_AA)
    return np.dstack([img*a[...,None],a]).astype(np.float32)
MAG=(376.0,386.0,270.0)
