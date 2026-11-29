# vertical, graded intro clip with a slow push-in that ends on the niqab
import sys, os, math, subprocess, numpy as np, cv2
sys.path.insert(0,os.path.dirname(__file__))
from engine import OW,OH,ss,smoother,clamp01
import vfx
DUST=vfx.Dust(n=90,seed=8)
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
    # max allowed crop = centre 1192x1080, fitted to the width; the rest of the tall frame is extended background
    cw=1192; x0=(W0-cw)//2
    sc=OW/cw; fh=int(H0*sc); top=int(OH*0.43-fh*0.5)
    bg=cv2.resize(img,(OW//8,OH//8),interpolation=cv2.INTER_AREA)
    bg=cv2.GaussianBlur(bg,(0,0),6); bg=cv2.resize(bg,(OW,OH),interpolation=cv2.INTER_LINEAR)
    yy=np.linspace(0,1,OH,dtype=np.float32)[:,None,None]
    navy=np.array([0x1C,0x20,0x27],np.float32)/255
    bg=bg*0.55+navy*0.45; bg*=0.65+0.35*np.exp(-((yy-0.45)/0.35)**2)
    glow=np.exp(-((yy-0.72)/0.18)**2)*np.array([0.20,0.03,0.03],np.float32)
    base=bg+glow
    fg=cv2.resize(img[:,x0:x0+cw],(OW,fh),interpolation=cv2.INTER_CUBIC)
    m=np.ones((fh,1,1),np.float32); f8=int(fh*0.12)
    m[:f8,0,0]=np.linspace(0,1,f8)**1.5; m[-f8:,0,0]=np.linspace(1,0,f8)**1.5
    base[top:top+fh]=base[top:top+fh]*(1-m)+fg*m
    beam=vfx.beam_mask(t); base+=beam[...,None]*np.array([0.06,0.06,0.07],np.float32)
    DUST.draw(base,t,(0,0),OW,beam)
    z=1.0+0.05*t/dur+1.1*ss((t-(dur-1.3))/1.3)**2
    fy_=top+fh*0.34
    M=np.array([[z,0,OW/2-z*OW/2],[0,z,fy_-z*fy_]],np.float32)
    f=cv2.warpAffine(base,M,(OW,OH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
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
