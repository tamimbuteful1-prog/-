import numpy as np, cv2, random
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'; A=S+'assets/'; F=S+'fonts/'
INK=(24,36,43); HAND=(52,75,113)
# --- printed photo of father & daughter, torn in two
fam=np.asarray(Image.open(A+'family_frame.png').convert('RGB'))
H,W=fam.shape[:2]
photo=fam[int(H*0.13):int(H*0.90),int(W*0.105):int(W*0.90)]
ph,pw=photo.shape[:2]; b=36
pr=np.zeros((ph+2*b,pw+2*b,3),np.uint8); pr[:]=(226,220,206); pr[b:b+ph,b:b+pw]=photo
noise=np.random.default_rng(2).normal(0,5,pr.shape[:2])[...,None]; pr=np.clip(pr+noise,0,255).astype(np.uint8)
h,w=pr.shape[:2]
# jagged tear line between father and daughter (around x=0.56)
rng=random.Random(5); xs=[]; x=w*0.56
for y in range(h):
    x+=rng.uniform(-2.2,2.2); x=min(max(x,w*0.50),w*0.62); xs.append(x)
xs=np.convolve(np.array(xs),np.ones(5)/5,'same')
yy,xx=np.mgrid[0:h,0:w]
left=(xx<xs[yy]).astype(np.float32); right=1-left
# white torn fibre edge on each half
for name,m,side in [('torn_father',left,-1),('torn_daughter',right,1)]:
    edge=cv2.dilate(m,np.ones((7,7),np.uint8))-m if False else (np.abs(xx-xs[yy])<6)&(m>0)
    img=pr.copy().astype(np.float32); img[edge]=img[edge]*0.2+np.array([240,236,228])*0.8
    a=cv2.GaussianBlur(m,(3,3),0.8)
    ys,xs2=np.where(a>0.05); crop=np.dstack([img,a*255]).astype(np.uint8)[ys.min():ys.max()+1,xs2.min():xs2.max()+1]
    Image.fromarray(crop).save(A+name+'.png'); print(name,crop.shape)
# --- handwritten notes on scraps
def note(name,src,txt,w_t,size_rel,col=HAND,fn='ArefRuqaa-700.ttf'):
    s=Image.open(A+src+'.png').convert('RGBA'); sc=w_t/s.size[0]; s=s.resize((int(s.size[0]*sc),int(s.size[1]*sc)),Image.LANCZOS)
    lay=Image.new('RGBA',s.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.text((s.size[0]/2,s.size[1]/2),txt,font=ImageFont.truetype(F+fn,int(s.size[1]*size_rel)),fill=col+(255,),anchor='mm')
    la=np.array(lay).astype(np.float32); sa=np.array(s).astype(np.float32); a=la[:,:,3:4]/255*0.93
    sa[:,:,:3]=sa[:,:,:3]*(1-a)+(la[:,:,:3]*sa[:,:,:3]/255)*a*0.35+la[:,:,:3]*a*0.65
    Image.fromarray(sa.astype(np.uint8)).save(A+name+'.png')
note('note_family','scrap6','الأسرة',700,0.42)
note('note_now','scrap3','الآن؟',640,0.5,col=INK,fn='Cairo-800.ttf')
