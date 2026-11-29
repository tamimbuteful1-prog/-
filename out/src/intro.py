# vertical, graded intro clip with a slow push-in that ends on the niqab
import sys, os, math, subprocess, numpy as np, cv2
sys.path.insert(0,os.path.dirname(__file__))
from engine import OW,OH,ss,smoother,clamp01
import vfx
src=sys.argv[1]; out=sys.argv[2]
W0,H0,FPS0=1920,1080,24
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H0,W0,3); n=len(fr); dur=n/FPS0
FPS=30; N=int(round(dur*FPS))
rng=np.random.default_rng(3); grain=[cv2.GaussianBlur(rng.standard_normal((OH,OW)).astype(np.float32),(0,0),0.7) for _ in range(6)]
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','30','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
# focus point = niqab/eyes (centre, upper third of the frame)
fx,fy=W0*0.5,H0*0.36
for i in range(N):
    t=i/FPS; k=min(n-1,int(t*FPS0)); img=fr[k].astype(np.float32)/255
    # base crop: full height, centred; push-in grows near the end
    z=1.0+0.06*t/dur+0.55*ss((t-(dur-1.3))/1.3)**2
    s=OH/H0*z
    cx=W0/2+(fx-W0/2)*min(1,(z-1)*2); cy=H0/2+(fy-H0/2)*min(1,(z-1)*2)
    M=np.array([[s,0,OW/2-s*cx],[0,s,OH/2-s*cy]],np.float32)
    f=cv2.warpAffine(img,M,(OW,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    # zoom blur while pushing
    zv=0.55*2*ss((t-(dur-1.3))/1.3)*(1/1.3)/FPS*4
    if zv>0.002:
        acc=f.copy(); m=6
        for j in range(1,m):
            sc=1-zv*j/m; Mz=np.array([[sc,0,OW/2*(1-sc)],[0,sc,OH*0.5*(1-sc)]],np.float32)
            acc+=cv2.warpAffine(f,Mz,(OW,OH),borderMode=cv2.BORDER_REFLECT)
        f=acc/m
    f=vfx.bloom(f); f=vfx.palette_grade(f,0.0); f=vfx.chroma(f)
    f=f*1.04+0.008+grain[i%6][...,None]*0.024
    f*=ss(t/0.4)
    ff.stdin.write((np.clip(f,0,1)*255+0.5).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print('intro',N,'frames',dur)
