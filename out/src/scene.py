import numpy as np, math, cv2, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from engine import *
F=S+'fonts/'
def font(n,s): return ImageFont.truetype(F+n,s)
DUR=93.0
# ======================= VO timing (estimated; replace with real VO marks) =======================
VO=[ (0.0,'مصدقين ان هاشتاق النقاب يستهدف النقاب؟'),(2.3,'يستهدف الأب'),
 (3.5,'عالم الاتصال جورج جيربنر صاغ نظرية الغرس الفكري'),(6.5,'وهي أن تكرار رسالة معينة في الإعلام ومنصات التواصل'),
 (9.6,'يجعل المتلقي يظنها هي الواقع السائد'),(11.2,'حتى لو كانت مخالفة للحقيقة'),
 (13.0,'وفي مجتمعات كثيرة شرقاً وغرباً'),(15.3,'تُبتز المرأة بشكل غير مباشر'),(17.0,'برفع تكاليف المعيشة'),
 (18.4,'وهدم مفهوم الأسرة'),(19.6,'وهدم علاقتها بأبوها من صغرها'),(21.3,'حتى تصير هدفاً سهلاً لسوق متلهف لاستغلالها'),
 (23.3,'ويكون المستفيد الأكبر رجال المال والنفوذ'),(25.0,'وليس المرأة نفسها'),
 (25.9,'يا بنات انتبهوا!'),(27.0,'هذا الهاشتاق مو لحماية حق المرأة'),(29.0,'هو لخلق ثغرة بين البنت وأبوها'),(31.0,'وتفكيك الأسرة'),
 (32.4,'وتفاعلنا وردودنا واقتباساتنا تزيد انتشاره'),(35.6,'مع إنه غير منطقي وأغلب التفاعل ضده أو من حسابات برا السعودية'),
 (39.4,'بس التكرار يحقق نظرية الغرس الفكري'),(41.6,'وبكذا نكون ساعدناهم يحققون هدفهم بغرس أفكار معادية داخل مجتمعنا'),
 (45.0,'والحل إننا نتجاهله تماماً'),(47.0,'لأن الهاشتاق يعيش بتفاعلنا ويموت بتجاهلنا'),
 (50.5,'فكروا بمنطق ولاحظوا'),(52.0,'موضوع النقاب والحجاب عند السعوديين حرية شخصية من زمان'),(55.2,'فإش معنى الآن بالذات وقت الأزمات؟'),
 (57.4,'وخاصةً اليوم والحرية تعززت أكثر بحكم قانون الأحوال الشخصية الجديد'),
 (61.5,'عندنا بحكم القانون، الرجل ملتزم باحترام استقلال المرأة المادي'),(64.8,'والإنفاق عليها'),(65.8,'وحقها بالعمل'),
 (66.9,'ومجتمعنا مترابط أسرياً واجتماعياً'),(69.0,'ولا يمكن ابتزاز البنت مادياً واستغلالها لصالح تجارة تعتمد على استغلال النساء لصالح الرجال'),
 (73.5,'يا زين أبوي..'),(75.0,'قسم بالله ما في أسبوع يمر بدون ما أذكر حبي وتقديري وإعجابي بأبوي'),(79.0,'وسنابات صديقاتي نفس الشي'),
 (80.8,'وأكيد كل بنات السعودية بعد'),(83.0,'خلونا نطلع هاشتاق #أبوي_حياتي'),(87.0,'[النهاية]') ]
# ======================= world layout =======================
items=[]; strokes=[]; threads=[]; pins=[]
def add(*a,**k): it=Item(*a,**k); items.append(it); return it
# -- A: hook
collage=add('collage_fixed',1850,1250,w=1400,rot=-2,z=2,height=6)
strip=add('strip_hashtag',2200,958,w=700,rot=3,z=3,height=2,t_in=0.0,drop='none')
add('coffee',820,620,w=620,rot=10,z=5,height=60)
add('archive',3300,300,w=900,rot=8,z=1,height=25)
fadv=add('father_adv',3050,1950,w=1000,rot=5,z=2,height=3)
# -- B: Gerbner
add('filmreel',1000,2560,w=760,rot=-6,z=2,height=30)
add('clapper',2300,2470,w=640,rot=-10,z=2,height=18)
add('lens',1250,3180,w=560,rot=0,z=3,height=70)
gerb=add('note_gerbner',1700,2820,w=760,rot=3,z=4,height=2,t_in=4.0,drop='drop',dur_in=0.6)
copies=[]
rng=random.Random(7)
cpos=[(2700,3050),(3150,2900),(2950,3420),(3400,3350),(2600,3600),(3250,3800),(2850,3900),(3550,2750)]
for i,(x,y) in enumerate(cpos):
    copies.append(add('father_adv',x,y,w=560,rot=rng.uniform(-14,14),z=6+i*0.01,height=2,t_in=6.6+i*0.36,drop='drop',dur_in=0.5,from_dx=rng.uniform(-80,80)))
add('stamp_false',3050,3400,w=600,rot=-9,z=8,height=0,t_in=11.55,drop='stamp',dur_in=0.35,mode='multiply',opacity=0.92,shadow=0)
# -- C: exploitation
add('bills_pile',1250,4350,w=1050,rot=-8,z=2,height=6,t_in=17.0,drop='drop',dur_in=0.7,from_dy=-400)
add('archive',1950,4800,w=800,rot=-4,z=1,height=25)
add('pocketwatch',1150,5150,w=760,rot=12,z=3,height=25)
mmoney=add('man_money',2950,4000,w=820,rot=6,z=4,height=2,t_in=21.6,drop='drop',dur_in=0.6)
add('man_seated',1950,5750,w=1150,rot=-3,z=3,height=2)
# -- D: family frame
fam=add('family_frame',3150,6650,w=1050,rot=-3,z=2,height=28)
wedge=add('strip_wedge',3150+40,6650-10,w=760,rot=-62,z=4,height=3,t_in=27.4,drop='slide',dur_in=1.6,from_dx=900,from_dy=-500,
          t_out=74.0,out='slide',dur_out=1.4,out_dx=-1400,out_dy=600)
# -- E: phone & social
phone=add('phone',1050,7450,w=600,rot=-4,z=3,height=14)
add('meyar_board',2050,7350,w=760,rot=5,z=2,height=3)
add('meyar_tweets',2350,8050,w=680,rot=-7,z=2,height=3)
add('laptop',600,8350,w=1050,rot=8,z=1,height=20)
mag=add('magnifier',2400,7700,w=620,rot=-20,z=9,height=60,t_in=35.8,drop='slide',dur_in=1.0,from_dx=700,from_dy=500)
def mag_anim(t,x,y,rot,sc,lift,op):
    u=clamp01((t-36.8)/2.6); e=smoother(u)
    x+= -330*e; y+= -420*e+60*math.sin(e*math.pi); rot+= 10*e
    return x,y,rot,sc,lift,op
mag.anim=mag_anim
add('scrap7',1650,7980,w=520,rot=-6,z=5.5,height=2,t_in=48.9,drop='drop',dur_in=0.45)
add('stamp_ignore',1650,7980,w=420,rot=-12,z=6,height=0,t_in=49.4,drop='stamp',dur_in=0.35,mode='multiply',opacity=0.92,shadow=0)
# rain of copies across the whole desk (wide shot)
rain=[]
avoid=[(3150,6650,800),(1050,7450,500),(1850,1250,500)]
i=0
while len(rain)<24:
    x=rng.uniform(400,4000); y=rng.uniform(2400,9000)
    if any(math.hypot(x-ax,y-ay)<r for ax,ay,r in avoid): continue
    rain.append(add('father_adv',x,y,w=rng.uniform(380,520),rot=rng.uniform(-25,25),z=7+i*0.01,height=2,t_in=39.7+i*0.2,drop='drop',dur_in=0.55,
        from_dx=rng.uniform(-150,150),t_out=44.6+rng.uniform(0,0.8),out='fade',dur_out=0.7)); i+=1
# -- G: logic
add('glasses',1750,9300,w=820,rot=-8,z=3,height=22)
add('polaroid',3000,9150,w=880,rot=7,z=2,height=40)
pw=add('pocketwatch',1150,9950,w=700,rot=-15,z=3,height=25)
nb=add('notebook',2550,10200,w=900,rot=4,z=2,height=30)
add('note_law',2650,9700,w=640,rot=-5,z=5,height=2,t_in=59.3,drop='drop',dur_in=0.6)
# -- H: rights
r1=add('right1',3500,10000,w=560,rot=4,z=5,height=2,t_in=62.6,drop='drop',dur_in=0.55,from_dx=200)
r2=add('right2',3450,10400,w=520,rot=-5,z=5,height=2,t_in=64.9,drop='drop',dur_in=0.55,from_dx=200)
r3=add('right3',3550,10800,w=520,rot=3,z=5,height=2,t_in=65.9,drop='drop',dur_in=0.55,from_dx=200)
add('bills_fan',1300,10950,w=980,rot=10,z=2,height=6)
add('stamp_reject',1350,10950,w=460,rot=-10,z=6,height=0,t_in=71.4,drop='stamp',dur_in=0.35,mode='multiply',opacity=0.92,shadow=0)
add('evidence',600,10100,w=560,rot=-12,z=2,height=12)
# -- I/J: warm + hashtag + end
abuy=add('note_abuy',3150,7500,w=820,rot=-3,z=5,height=2,t_in=83.2,drop='drop',dur_in=0.55)
add('end_initiative',2700,5450,w=820,rot=-3,z=8,height=2,t_in=86.7,drop='drop',dur_in=0.6)
add('end_qr',3560,5500,w=700,rot=4,z=8.1,height=2,t_in=87.2,drop='drop',dur_in=0.6)
# ---------------- pen strokes (world polylines)
def ellipse_pts(cx,cy,rx,ry,rot=0,turns=1.12,n=120,seed=1,jit=0.03):
    r=random.Random(seed); pts=[]
    a0=r.uniform(0,6.28); th=math.radians(rot)
    for i in range(n):
        a=a0+2*math.pi*turns*i/(n-1); k=1+jit*math.sin(a*2.3+seed)+0.04*i/n
        x=rx*k*math.cos(a); y=ry*k*math.sin(a)
        pts.append((cx+x*math.cos(th)-y*math.sin(th),cy+x*math.sin(th)+y*math.cos(th)))
    return np.array(pts)
def line_pts(p0,p1,n=30,bow=0.0):
    p0=np.array(p0,float);p1=np.array(p1,float);t=np.linspace(0,1,n)[:,None]
    d=p1-p0; nrm=np.array([-d[1],d[0]])/max(1e-6,np.hypot(*d))
    return p0+d*t+nrm*np.sin(np.pi*t)*bow
def check_pts(cx,cy,s):
    return np.vstack([line_pts((cx-s*0.5,cy),(cx-s*0.1,cy+s*0.45),10,s*0.05),line_pts((cx-s*0.1,cy+s*0.45),(cx+s*0.6,cy-s*0.55),14,-s*0.06)])
RED=(0.62,0.18,0.17)
strokes.append(dict(pts=ellipse_pts(3070,1880,330,300,seed=2),t0=2.55,t1=3.25,col=RED,w=9))      # circle the father
strokes.append(dict(pts=ellipse_pts(1150,5150,330,300,seed=5),t0=20.0,t1=20.8,col=RED,w=9))     # childhood / watch
strokes.append(dict(pts=ellipse_pts(1950,5550,260,230,seed=8),t0=23.6,t1=24.3,col=RED,w=10))    # the faceless beneficiary
strokes.append(dict(pts=line_pts((1650,4600),(2300,4950),20,30),t0=18.6,t1=19.0,col=RED,w=12))  # cross out family archive
strokes.append(dict(pts=line_pts((2300,4620),(1640,4960),20,-30),t0=19.0,t1=19.35,col=RED,w=12))
strokes.append(dict(pts=ellipse_pts(1150,9950,300,290,seed=11),t0=55.7,t1=56.4,col=RED,w=9))    # crisis timing
for i,(r,t0) in enumerate([(r1,63.3),(r2,65.3),(r3,66.3)]):
    strokes.append(dict(pts=check_pts(r.x-r.sp.w*r.scale*0.5+30,r.y-10,90),t0=t0,t1=t0+0.35,col=RED,w=11))
strokes.append(dict(pts=line_pts((2900,7700),(3420,7690),30,-8),t0=84.6,t1=85.1,col=RED,w=10))   # underline #أبوي_حياتي
# ---------------- threads (world beziers, with pins)
def thread(p0,p1,t0,t1,sag=120): threads.append(dict(p0=p0,p1=p1,t0=t0,t1=t1,sag=sag)); pins.extend([(p0,t0),(p1,t1)])
thread((2250,1010),(3020,1700),2.35,3.0,sag=90)       # hashtag -> father
thread((2800,10150),(3380,9980),67.0,67.6,100)
thread((2800,10300),(3300,10420),67.3,67.9,80)
thread((2800,10450),(3380,10780),67.6,68.2,110)
thread((3150,7300),(3150,6980),85.2,85.8,40)          # #أبوي_حياتي -> frame
# ---------------- camera keys (t, x, y, visible width, rotation)
K=[(0.0,1850,1150,2500,9),(1.9,1950,1200,1350,2),(2.25,2050,1250,1300,1),
   (2.9,2950,1800,1150,-1),(3.4,2990,1830,1120,-1.5),
   (4.6,1680,2780,1250,2),(6.2,1700,2800,1100,2.5),
   (7.4,2950,3300,1450,-2),(9.4,3050,3350,1350,-2.5),(11.0,3000,3350,2100,-1),(12.6,3050,3400,1550,-2),
   (14.6,1600,4350,1450,2),(16.6,1450,4400,1450,3),(18.3,1500,4450,1500,2),(19.4,2200,4750,1300,0),
   (21.0,1250,5150,1250,-2),(22.4,2900,4050,1250,-3),(23.2,2850,4100,1200,-3),
   (24.4,1950,5600,1050,1),(25.4,1980,5650,1300,1.5),
   (26.5,3100,6600,1450,-2),(28.5,3150,6650,1300,-2.5),(30.5,3170,6650,1150,-3),(32.0,3150,6650,1500,-2),
   (33.4,1100,7350,1050,-2),(35.4,1080,7400,980,-2.5),
   (37.0,2100,7500,1350,3),(39.2,2050,7350,1250,4),
   (41.6,2200,5600,4300,0),(44.4,2150,5700,4600,-1),
   (46.2,1150,7500,1250,-2),(48.4,1120,7480,1050,-3),(49.8,1350,7650,1300,-2),
   (51.6,1800,9300,1250,3),(53.8,2950,9150,1300,4),(55.4,1200,9900,1150,-2),(57.0,1200,9950,1100,-3),
   (59.2,2600,10000,1300,2),(61.2,2580,10150,1150,3),
   (63.2,3350,10150,1250,0),(66.6,3350,10450,1400,-1),(68.6,3000,10300,1900,0),
   (70.6,1350,10850,1250,-4),(72.6,1330,10900,1150,-5),
   (74.4,3150,6700,1450,-1),(76.4,3150,6650,1250,-2),(78.6,3150,6640,1050,-2.5),
   (79.8,1080,7420,1000,-2),(80.9,1100,7420,1050,-2),(82.6,2200,7000,2600,0),
   (84.0,3150,7450,1150,-2),(85.6,3150,7350,1250,-2.5),
   (87.6,3150,5550,1700,-1),(93.0,3150,5560,1480,-2)]
cam=Camera(K)
# warm grade weight over time
def warmth(t): return ss((t-73.6)/1.2)*(1-ss((t-86.5)/1.5)*0.5)
def dof(t): return 1.0
# ---------------- dynamic phone screen
SCR=(44,38,690,1422,80)
def phone_screen(t):
    x0,y0,x1,y1,rad=SCR; W,H=x1-x0,y1-y0
    if t<32.0: return None
    im=Image.new('RGB',(W,H),(10,12,16)); d=ImageDraw.Draw(im)
    if t<79.0:
        # social feed (generic dark UI)
        g=(28,32,38); tx=(232,232,228); mu=(120,126,134)
        scroll=int(140*smoother((t-33.0)/9.0))
        def card(y,big=False):
            d.ellipse((W-110,y+20,W-30,y+100),fill=(70,76,86))
            d.rounded_rectangle((W-360,y+36,W-130,y+58),8,fill=(60,66,76)); d.rounded_rectangle((W-300,y+70,W-130,y+86),8,fill=(46,52,60))
            if big:
                d.text((W-40,y+150),'هاشتاق النقاب',font=font('Cairo-800.ttf',74),fill=tx,anchor='ra')
                d.rounded_rectangle((60,y+270,W-40,y+292),10,fill=(54,60,68)); d.rounded_rectangle((200,y+310,W-40,y+332),10,fill=(54,60,68))
            else:
                for k in range(2): d.rounded_rectangle((60+k*120,y+120+k*36,W-130,y+140+k*36),9,fill=(48,54,62))
        card(150-scroll,big=True)
        # counters accelerate with interaction
        e=clamp01((t-32.4)/7.0); e=e**1.6
        if t>46.6: e=e*(1-0.0)  # frozen when ignored
        vals=[int(30+e*48200),int(12+e*21900),int(80+e*96400)]
        labels=['ردود','اقتباسات','إعجاب']
        def fmt(v): return f'{v/1000:.1f}K' if v>=1000 else str(v)
        cy=150-scroll+380
        for k,(v,l) in enumerate(zip(vals,labels)):
            cx=W-60-k*200
            d.text((cx,cy),fmt(v),font=font('Plex-700.ttf',40),fill=tx,anchor='ra')
            d.text((cx,cy+50),l,font=font('Plex-500.ttf',28),fill=mu,anchor='ra')
        d.line((40,cy+110,W-40,cy+110),fill=(40,44,52),width=2)
        nrep=int(2+e*6)
        for k in range(nrep):
            card(cy+130+k*210-int(e*240))
        d.rectangle((0,0,W,120),fill=(10,12,16)); d.text((W/2,70),'المتداول',font=font('Plex-700.ttf',38),fill=tx,anchor='mm')
        img=np.asarray(im).astype(np.float32)/255
        # screen turns off when we ignore it
        off=ss((t-46.6)/0.5)
        img=img*(1-off)
    else:
        # warm "snap" of father & daughter
        fam=Image.open(A+'family_frame.png').convert('RGB')
        fw,fh=fam.size; crop=fam.crop((int(fw*0.27),int(fh*0.12),int(fw*0.80),int(fh*0.92)))
        crop=crop.resize((W,int(W*crop.size[1]/crop.size[0])),Image.LANCZOS)
        im.paste(crop,(0,(H-crop.size[1])//2))
        d=ImageDraw.Draw(im,'RGBA'); d.rectangle((0,H*0.66,W,H*0.66+96),fill=(0,0,0,140))
        d.text((W/2,H*0.66+48),'يا زين أبوي',font=font('Plex-700.ttf',50),fill=(255,255,255),anchor='mm')
        img=np.asarray(im).astype(np.float32)/255
        on=ss((t-79.0)/0.35); img=img*on
    # glass reflection
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    refl=np.clip(1-np.abs((xx/W*0.8+yy/H*0.6)-0.55)/0.18,0,1)*0.06
    img=np.clip(img+refl[...,None],0,1)
    a=np.zeros((H,W),np.float32); cv2.rectangle(a,(rad,0),(W-rad,H),1,-1); cv2.rectangle(a,(0,rad),(W,H-rad),1,-1)
    for (cx,cy) in [(rad,rad),(W-rad,rad),(rad,H-rad),(W-rad,H-rad)]: cv2.circle(a,(cx,cy),rad,1,-1,cv2.LINE_AA)
    out=np.dstack([img*a[...,None],a]).astype(np.float32)
    return out
MAG=(376.0,386.0,270.0)   # glass centre & radius in magnifier sprite px
