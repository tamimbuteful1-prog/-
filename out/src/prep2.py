import cv2, numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'
A=S+'assets/'
# 1) remove enclosed pure-white holes
for n in ['filmreel','polaroid','pocketwatch','evidence','laptop']:
    img=np.array(Image.open(A+n+'.png')).astype(np.float32)
    rgb=img[:,:,:3]; d=255-rgb.min(2); sat=rgb.max(2)-rgb.min(2)
    cand=((d<9)&(sat<8)&(img[:,:,3]>200)).astype(np.uint8)
    num,lab,st,_=cv2.connectedComponentsWithStats(cand)
    hole=np.zeros_like(cand)
    for i in range(1,num):
        if st[i,4]>1500: hole[lab==i]=1
    hole=cv2.dilate(hole,np.ones((3,3),np.uint8))
    soft=np.clip((d-3)/16,0,1)
    a=img[:,:,3]/255
    band=cv2.dilate(hole,np.ones((7,7),np.uint8))
    a=np.where(hole==1,0,np.where(band==1,np.minimum(a,soft),a))
    img[:,:,3]=cv2.GaussianBlur(a.astype(np.float32),(3,3),0.8)*255
    Image.fromarray(img.astype(np.uint8)).save(A+n+'.png'); print(n,'holes',int(hole.sum()))
# 2) bills via grabcut
for n in ['bills_fan','bills_pile']:
    img=np.array(Image.open(S+'src/'+n+'.png').convert('RGB'))
    h,w=img.shape[:2]
    small=cv2.resize(img,(w//2,h//2))
    mask=np.full(small.shape[:2],cv2.GC_PR_BGD,np.uint8)
    # bills are high-frequency detail: probable foreground where texture is strong
    g=cv2.cvtColor(small,cv2.COLOR_RGB2GRAY).astype(np.float32)
    tex=cv2.GaussianBlur(np.abs(cv2.Laplacian(g,cv2.CV_32F)),(0,0),3)
    mask[tex>10]=cv2.GC_PR_FGD
    mask[tex>25]=cv2.GC_FGD
    mask[:6,:]=cv2.GC_BGD;mask[-6:,:]=cv2.GC_BGD;mask[:,:6]=cv2.GC_BGD;mask[:,-6:]=cv2.GC_BGD
    bgd=np.zeros((1,65),np.float64);fgd=np.zeros((1,65),np.float64)
    cv2.grabCut(small,mask,None,bgd,fgd,6,cv2.GC_INIT_WITH_MASK)
    m=((mask==1)|(mask==3)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    num,lab,st,_=cv2.connectedComponentsWithStats(m); big=1+np.argmax(st[1:,4]); m=(lab==big).astype(np.uint8)
    ff=m.copy(); mk=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8); cv2.floodFill(ff,mk,(0,0),1); m=m|(1-ff)
    m=cv2.resize(m.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR)
    m=cv2.GaussianBlur(m,(5,5),1.5); m=np.clip((m-0.5)*3+0.5,0,1)
    rgba=np.dstack([img,(m*255).astype(np.uint8)])
    ys,xs=np.where(m>0.05); rgba=rgba[ys.min():ys.max(),xs.min():xs.max()]
    Image.fromarray(rgba).save(A+n+'.png'); print(n,rgba.shape)
