# intro: the clip plays inside a large printed paper lying on the desk
import sys, os, math, subprocess, numpy as np, cv2
sys.path.insert(0,os.path.dirname(__file__))
import render3 as R
from engine import OW,OH,ss,smoother,cam_matrix
import vfx
src=sys.argv[1]; out=sys.argv[2]
W0,H0,FPS0=1920,1080,24
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H0,W0,3); n=len(fr); dur=float(sys.argv[3]) if len(sys.argv)>3 else n/FPS0; N=int(round(dur*30))
R.init(); DUST=vfx.Dust(n=90,seed=8)
cw=1192; x0=(W0-cw)//2
PW=int(OW*0.86); PH=int(PW*H0/cw); B=int(PW*0.045)         # photo size + paper border
paper=np.zeros((PH+2*B,PW+2*B,3),np.float32)+np.array([0xD4,0xCD,0xBD],np.float32)/255
rng=np.random.default_rng(1); paper+=cv2.GaussianBlur(rng.standard_normal(paper.shape[:2]).astype(np.float32),(0,0),1.2)[...,None]*0.02
ph,pw=paper.shape[:2]
alpha=np.ones((ph,pw),np.float32)
sh=cv2.GaussianBlur(np.pad(alpha,40),(0,0),18)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','30','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for i in range(N):
    t=i/30; k=min(n-1,int(t*FPS0))
    # desk under the paper, camera drifting slowly; push toward the eyes at the end
    z=1.0+0.04*t/dur+1.25*ss((t-(dur-1.4))/1.4)**2
    M=R.cam_matrix(700+t*6,-600,OW*1.0,1.5)
    frame=np.empty((OH,OW,3),np.float32); R.draw_desk(frame,M)
    sheet=paper.copy()
    photo=cv2.resize(fr[k][:,x0:x0+cw].astype(np.float32)/255,(PW,PH),interpolation=cv2.INTER_AREA)
    sheet[B:B+PH,B:B+PW]=photo*0.97+0.015
    # place paper (slight rotation) with soft shadow
    ang=math.radians(-2.0); c,s=math.cos(ang),math.sin(ang)
    cx,cy=OW/2,OH*0.44
    A=np.array([[c,-s,cx-(c*pw/2-s*ph/2)],[s,c,cy-(s*pw/2+c*ph/2)]],np.float32)
    As=A.copy(); As[0,2]+=14-40; As[1,2]+=22-40
    shw=cv2.warpAffine(sh,As,(OW,OH)); frame*=1-0.6*shw[...,None]
    a=cv2.warpAffine(alpha,A,(OW,OH)); img=cv2.warpAffine(sheet,A,(OW,OH),flags=cv2.INTER_LINEAR)
    frame=frame*(1-a[...,None])+img*a[...,None]
    # camera push into the eyes
    fy=cy-PH*0.5+PH*0.36
    Z=np.array([[z,0,OW/2-z*OW/2],[0,z,fy-z*fy]],np.float32)
    frame=cv2.warpAffine(frame,Z,(OW,OH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    zv=2.5*ss((t-(dur-1.4))/1.4)*0.02
    if zv>0.002:
        acc=frame.copy()
        for j in range(1,6):
            sc=1-zv*j/6; Mz=np.array([[sc,0,OW/2*(1-sc)],[0,sc,fy*(1-sc)]],np.float32); acc+=cv2.warpAffine(frame,Mz,(OW,OH),borderMode=cv2.BORDER_REFLECT)
        frame=acc/6
    frame=frame*R.ATT
    beam=vfx.beam_mask(t); frame+=beam[...,None]*np.array([0.11,0.10,0.085],np.float32)*0.7
    DUST.draw(frame,t,(0,0),OW,beam)
    frame=vfx.bloom(frame); frame=vfx.palette_grade(frame,0); frame=vfx.chroma(frame)
    frame=frame*1.04+0.008+R.GRAIN[i%6][...,None]*0.024
    frame*=ss(t/0.4)
    ff.stdin.write((np.clip(frame,0,1)*255+0.5).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print('ok',N)
