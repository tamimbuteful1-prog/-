import cv2, numpy as np, glob, os, sys
from PIL import Image
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'
src=S+'src/'; out=S+'assets/'; os.makedirs(out,exist_ok=True)
def f(p): return glob.glob(src+'*'+p+'*')[0]
names={ 'pocketwatch':'0E189FE1','pin':'70EA2731','laptop':'9B07CB63','magnifier':'1A10E9C5',
 'archive':'54C8289E','wood':'C21295BC','scraps1':'1D5ABF41','collage':'4E1BDD3E','lens':'97AAC3C8',
 'meyar_board':'7923C83C','scraps2':'A47978A1','coffee':'C6E5F1A3','meyar_board2':'1D627865',
 'filmreel':'62F6AE29','scraps3':'8D6A813F','meyar_board3':'677B4F45','glasses':'96761A1F',
 'meyar_tweets':'14DCE44E','clapper':'CEF9E53A','blankpapers':'826B3010','evidence':'F76DA357',
 'phone':'1E885F92','notebook':'C0A97048','polaroid':'274E251A','father_adv':'E029DF00'}
def cut_white(img, T=10, soft=18):
    rgb=img[:,:,:3].astype(np.float32)
    d=255-rgb.min(2)                       # distance from white
    sat=rgb.max(2)-rgb.min(2)
    cand=((d<T)&(sat<12)).astype(np.uint8)
    h,w=cand.shape
    mask=np.zeros((h+2,w+2),np.uint8); ff=cand.copy()*255
    # flood from border pixels that are candidates
    bg=np.zeros_like(cand)
    num,lab=cv2.connectedComponents(cand)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border)).astype(np.uint8)
    # soft edge: in a band near bg use whiteness to derive alpha
    band=cv2.dilate(bg,np.ones((5,5),np.uint8),iterations=1)
    a=np.where(bg==1,0.0,1.0)
    soft_a=np.clip((d-3)/soft,0,1)
    a=np.where((band==1)&(bg==0),np.minimum(1,soft_a+0.0),a)
    a=cv2.GaussianBlur(a.astype(np.float32),(3,3),0.8)
    # remove tiny islands of foreground
    fg=(a>0.5).astype(np.uint8)
    num,lab,st,_=cv2.connectedComponentsWithStats(fg)
    keep=np.zeros(num,bool); keep[1:]=st[1:,4]>400
    a=a*keep[lab]*1.0 + a*(fg==0)
    a=np.clip(a,0,1)
    # decontaminate white fringe
    al=np.maximum(a,1e-3)[...,None]
    col=np.clip((rgb-(1-al)*255)/al,0,255)
    col=np.where(a[...,None]>0.98,rgb,col)
    return np.dstack([col,a*255]).astype(np.uint8)
def save(name,arr): Image.fromarray(arr,'RGBA').save(out+name+'.png'); print(name,arr.shape)
def crop_alpha(arr,pad=8):
    ys,xs=np.where(arr[:,:,3]>8)
    y0,y1,x0,x1=max(ys.min()-pad,0),ys.max()+pad,max(xs.min()-pad,0),xs.max()+pad
    return arr[y0:y1,x0:x1]
for n,k in names.items():
    p=f(k)
    if n in('wood',):
        Image.open(p).convert('RGB').save(out+'wood.png'); continue
    img=np.array(Image.open(p).convert('RGBA'))
    save(n,crop_alpha(cut_white(img)))
# new PNGs: fix alpha 252/253 -> 255, clean yellow halo by eroding alpha 2px
for n in ['man_seated','man_money']:
    img=np.array(Image.open(src+n+'.png').convert('RGBA')).astype(np.float32)
    a=img[:,:,3]/255.0
    a=np.where(a>0.5,1.0,0.0).astype(np.float32)
    a=cv2.erode(a,np.ones((3,3),np.uint8),iterations=2)
    # kill yellow fringe pixels: strongly saturated yellow near the edge
    r,g,b=img[:,:,0],img[:,:,1],img[:,:,2]
    edge=cv2.dilate(1-a,np.ones((9,9),np.uint8))>0
    yellow=(r>150)&(g>130)&(b<90)&edge
    a[yellow]=0
    a=cv2.GaussianBlur(a,(3,3),0.9)
    img[:,:,3]=a*255
    save(n,crop_alpha(img.astype(np.uint8)))
# bills: separate bills from the glow/dark vignette background
for n in ['bills_fan','bills_pile']:
    img=np.array(Image.open(src+n+'.png').convert('RGBA'))
    rgb=img[:,:,:3].astype(np.float32)
    hsv=cv2.cvtColor(img[:,:,:3],cv2.COLOR_RGB2HSV).astype(np.float32)
    # the background glow is smooth: detect via local texture (bills are textured / have edges)
    gray=cv2.cvtColor(img[:,:,:3],cv2.COLOR_RGB2GRAY).astype(np.float32)
    lap=np.abs(cv2.Laplacian(gray,cv2.CV_32F,ksize=3))
    tex=cv2.GaussianBlur(lap,(0,0),6)
    m=(tex>6).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((15,15),np.uint8))
    num,lab,st,_=cv2.connectedComponentsWithStats(m)
    big=1+np.argmax(st[1:,4]); m=(lab==big).astype(np.uint8)
    # fill holes
    ff=m.copy(); h,w=m.shape; mk=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,mk,(0,0),1)
    m=m|(1-ff)
    m=cv2.erode(m,np.ones((5,5),np.uint8),iterations=2)
    a=cv2.GaussianBlur(m.astype(np.float32),(5,5),1.2)
    img[:,:,3]=(a*255).astype(np.uint8)
    save(n,crop_alpha(img))
# father-daughter: flatten the frame face to a top-down rectangle
img=np.array(Image.open(src+'father_daughter.png').convert('RGB'))
outer=np.float32([[237,91],[1227,60],[1340,867],[349,987]])
W,H=1080,900
M=cv2.getPerspectiveTransform(outer,np.float32([[0,0],[W,0],[W,H],[0,H]]))
flat=cv2.warpPerspective(img,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
a=np.full((H,W),255,np.uint8)
save('family_frame',np.dstack([flat,a]))
