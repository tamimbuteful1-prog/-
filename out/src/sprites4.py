import numpy as np, cv2, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'; A=S+'assets/'; F=S+'fonts/'
INK=(24,36,43); RED=(0xB5,0x3A,0x3A); MUTE=(110,112,112)
def f(n,s): return ImageFont.truetype(F+n,s)
W,H=900,1010
im=Image.new('RGBA',(W,H),(0xEB,0xE6,0xD7,255)); d=ImageDraw.Draw(im)
# header: blurred avatar + name
d.ellipse((W-140,40,W-40,140),fill=(120,124,128,255))
d.rounded_rectangle((W-470,58,W-165,88),12,fill=(150,150,148,255)); d.rounded_rectangle((W-400,102,W-165,122),10,fill=(185,182,176,255))
d.text((W-45,200),'هاشتاق النقاب',font=f('Cairo-800.ttf',64),fill=INK,anchor='ra')
d.rounded_rectangle((60,268,W-45,290),10,fill=(190,186,178,255))
fa=Image.open(A+'father_adv.png').convert('RGB'); fw,fh=fa.size
ph=int((W-90)*0.58); crop=fa.crop((int(fw*0.04),int(fh*0.06),int(fw*0.96),int(fh*0.94))).resize((W-90,ph),Image.LANCZOS)
m=Image.new('L',crop.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,crop.size[0],crop.size[1]),28,fill=255)
im.paste(crop,(45,320),m)
y=320+ph+50
for i,(lab,val) in enumerate([('ردود','8.4K'),('اقتباسات','12K'),('إعجاب','31K')]):
    x=W-60-i*270
    d.text((x,y),val,font=f('Plex-700.ttf',44),fill=INK,anchor='rm')
    d.text((x-120,y),lab,font=f('Plex-500.ttf',30),fill=MUTE,anchor='rm')
im=im.crop((0,0,W,y+60))
a=np.array(im).astype(np.float32)
n=cv2.GaussianBlur(np.random.default_rng(3).standard_normal(a.shape[:2]).astype(np.float32),(0,0),1.1)
a[:,:,:3]+=n[...,None]*5
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(A+'msg_father.png'); print('msg',a.shape)
# clearer stamp: bright theme red, solid
def stamp(name,txt,w):
    fnt=f('Cairo-800.ttf',120); b=fnt.getbbox(txt); tw,th=b[2]-b[0],b[3]-b[1]
    Wd,Hd=tw+120,th+110
    im=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([8,8,Wd-8,Hd-8],radius=18,outline=RED+(255,),width=14,fill=(0xEB,0xE6,0xD7,235))
    d.text((Wd/2,Hd/2),txt,font=fnt,fill=RED+(255,),anchor='mm')
    im=im.resize((w,int(Hd*w/Wd)),Image.LANCZOS); im.save(A+name+'.png')
stamp('stamp_false2','مخالف للحقيقة',640)
