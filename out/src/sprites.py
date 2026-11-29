import cv2, numpy as np, qrcode, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'
A=S+'assets/'; F=S+'fonts/'
INK=(24,36,43); HAND=(52,75,113); RED=(158,47,44)
def font(n,s): return ImageFont.truetype(F+n,s)
def load(n): return Image.open(A+n+'.png').convert('RGBA')
# ---- split scrap sheets into single scraps
scraps=[]
for n in ['scraps1','scraps2','scraps3']:
    im=np.array(load(n)); a=(im[:,:,3]>40).astype(np.uint8)
    num,lab,st,_=cv2.connectedComponentsWithStats(a)
    for i in range(1,num):
        if st[i,4]<20000: continue
        x,y,w,h=st[i,:4]; c=im[y:y+h,x:x+w].copy(); c[:,:,3]=c[:,:,3]*(lab[y:y+h,x:x+w]==i)
        scraps.append(Image.fromarray(c))
scraps.sort(key=lambda s:-s.size[0]/s.size[1])
for i,s in enumerate(scraps): s.save(A+f'scrap{i}.png')
print('scraps',[s.size for s in scraps])
def on_scrap(idx, draw_fn, scale=1.0, name=None):
    s=scraps[idx].copy()
    if scale!=1: s=s.resize((int(s.size[0]*scale),int(s.size[1]*scale)),Image.LANCZOS)
    layer=Image.new('RGBA',s.size,(0,0,0,0)); d=ImageDraw.Draw(layer)
    draw_fn(d,s.size)
    # ink sits in the paper: mask by paper alpha, slight multiply look
    la=np.array(layer).astype(np.float32); sa=np.array(s).astype(np.float32)
    a=la[:,:,3:4]/255*0.93
    sa[:,:,:3]=sa[:,:,:3]*(1-a)+ (la[:,:,:3]*sa[:,:,:3]/255)*a*0.35 + la[:,:,:3]*a*0.65
    out=Image.fromarray(sa.astype(np.uint8))
    if name: out.save(A+name+'.png')
    return out
def text_layer(txt,fnt,col,stroke=0):
    b=fnt.getbbox(txt); w,h=b[2]-b[0]+40,b[3]-b[1]+40
    im=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(im).text((20-b[0],20-b[1]),txt,font=fnt,fill=col+(255,))
    return im
def rough(im,amt=0.6):
    # ink roughness: erode edges with noise
    a=np.array(im).astype(np.float32); al=a[:,:,3]/255
    n=cv2.GaussianBlur(np.random.rand(*al.shape).astype(np.float32),(0,0),1.2)
    al=np.clip(al*(0.75+0.5*n)*1.1,0,1); a[:,:,3]=al*255; return Image.fromarray(a.astype(np.uint8))
# ---- hashtag strips (Cairo ink + red box)
def strip(name, idx, w_target):
    s=scraps[idx]; sc=w_target/s.size[0]
    def dr(d,sz):
        W,H=sz; f=font('Cairo-800.ttf',int(H*0.42))
        d.rectangle([W*0.08,H*0.16,W*0.92,H*0.84],outline=RED+(255,),width=max(4,int(H*0.045)))
        d.text((W/2,H/2),'هاشتاق النقاب',font=f,fill=INK+(255,),anchor='mm')
    on_scrap(idx,dr,sc,name)
strip('strip_hashtag',2,760)
strip('strip_wedge',1,700)
# ---- handwritten notes
def note(name,idx,lines,w_target,col=HAND,fn='ArefRuqaa-700.ttf',rel=0.34):
    s=scraps[idx]; sc=w_target/s.size[0]
    def dr(d,sz):
        W,H=sz; n=len(lines); 
        for i,(t,k) in enumerate(lines):
            f=font(fn,int(H*rel*k)); y=H*(i+1)/(n+1)
            d.text((W/2,y),t,font=f,fill=col+(255,),anchor='mm')
    on_scrap(idx,dr,sc,name)
note('note_gerbner',2,[('نظرية الغرس الفكري',1.0),('جورج جيربنر',0.6)],820,rel=0.30)
note('note_law',3,[('قانون الأحوال',1.0),('الشخصية',1.0)],760,rel=0.24)
note('right1',4,[('استقلالها المادي',1.0)],600,rel=0.30)
note('right2',5,[('النفقة عليها',1.0)],560,rel=0.32)
note('right3',6,[('حقها في العمل',1.0)],560,rel=0.32)
note('note_abuy',0,[('#أبوي_حياتي',1.0)],900,col=INK,fn='Cairo-800.ttf',rel=0.62)
# ---- stamps
def stamp(name,txt,w):
    f=font('Cairo-800.ttf',120); t=text_layer(txt,f,RED)
    W,H=t.size[0]+100,t.size[1]+90
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([8,8,W-8,H-8],radius=18,outline=RED+(255,),width=12)
    im.alpha_composite(t,((W-t.size[0])//2,(H-t.size[1])//2-6))
    im=rough(im); im=im.resize((w,int(H*w/W)),Image.LANCZOS); im.save(A+name+'.png')
stamp('stamp_false','مخالف للحقيقة',620)
stamp('stamp_ignore','تجاهَل',420)
stamp('stamp_reject','مرفوض',440)
# ---- A4-ish paper base
def paper(W,H,seed=1):
    rng=np.random.default_rng(seed)
    base=np.zeros((H,W,3),np.float32)+np.array([203,201,190],np.float32)
    n=cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),1.0)-0.5
    n2=cv2.GaussianBlur(rng.random((H//8,W//8)).astype(np.float32),(0,0),3); n2=cv2.resize(n2,(W,H))-0.5
    base+= (n*14+n2*18)[...,None]
    yy,xx=np.mgrid[0:H,0:W]
    grad=1+0.06*(1-yy/H)-0.04*(xx/W); base*=grad[...,None]
    for (x0,y0,x1,y1) in [(0,H*0.35,W,H*0.42),(W*0.55,0,W*0.48,H)]:
        d=((xx-x0)*(y1-y0)-(yy-y0)*(x1-x0))/np.hypot(x1-x0,y1-y0)
        base-= (np.exp(-(d/2.5)**2)*14)[...,None]; base+= (np.exp(-((d-4)/3)**2)*7)[...,None]
    a=np.full((H,W),255,np.float32)
    # slightly irregular edges
    e=np.zeros((H,W),np.float32); e[:]=1
    a=cv2.GaussianBlur(a,(3,3),0.7)
    return Image.fromarray(np.dstack([np.clip(base,0,255),a]).astype(np.uint8))
# end card: initiative paper (recreated logo typography)
P=paper(900,1100,3); d=ImageDraw.Draw(P)
d.text((450,170),'مبادرة',font=font('Plex-700.ttf',70),fill=INK,anchor='mm')
for i,(t,c) in enumerate([('جندي على',INK),('الحدود',INK),('الرقمية',RED)]):
    d.text((450,380+i*220),t,font=font('Cairo-800.ttf',165),fill=c,anchor='mm')
P.save(A+'end_initiative.png')
Q=paper(760,980,5); d=ImageDraw.Draw(Q)
d.text((380,110),'منصة معيار',font=font('Cairo-800.ttf',110),fill=INK,anchor='mm')
qr=qrcode.QRCode(border=1,box_size=20); qr.add_data('https://tamimimpact.com/'); qr.make()
qi=qr.make_image(fill_color=(24,36,43),back_color=(203,201,190)).convert('RGB').resize((560,560),Image.NEAREST)
Q.paste(qi,(100,220))
d.text((380,850),'tamimimpact.com',font=font('Plex-700.ttf',54),fill=INK,anchor='mm')
Q.save(A+'end_qr.png')
# ---- collage fix: cover printed hashtags
C=load('collage'); 
# small tweet hashtag -> repaint paper and write replacement
arr=np.array(C).astype(np.float32)
x0,y0,x1,y1=170,468,420,566
patch=np.median(arr[440:455,250:400,:3].reshape(-1,3),0)
yy,xx=np.mgrid[y0:y1,x0:x1]
feather=np.clip(np.minimum.reduce([xx-x0,x1-xx,yy-y0,y1-yy])/6.0,0,1)[...,None]
arr[y0:y1,x0:x1,:3]=arr[y0:y1,x0:x1,:3]*(1-feather)+(patch+np.random.randn(y1-y0,x1-x0,1)*1.5)*feather
C=Image.fromarray(arr.astype(np.uint8)); d=ImageDraw.Draw(C)
d.text((412,490),'حان وقت التغيير..',font=font('Plex-500.ttf',29),fill=(35,35,35),anchor='rm')
d.text((412,527),'هاشتاق النقاب',font=font('Plex-500.ttf',29),fill=(35,35,35),anchor='rm')
C.save(A+'collage_fixed.png')
print('done')
