import sys, os, math, subprocess, numpy as np, cv2
sys.path.insert(0,os.path.dirname(__file__))
os.environ['SCALE']='1'
from engine import OW,OH,ss
import vfx
src=sys.argv[1]; out=sys.argv[2]
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-vf','fps=30,scale=1080:1920','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,1920,1080,3); N=len(fr)
DUST=vfx.Dust(n=80,seed=12)
rng=np.random.default_rng(5); grain=[cv2.GaussianBlur(rng.standard_normal((OH,OW)).astype(np.float32),(0,0),0.7) for _ in range(6)]
caps=[(0.45,1.95,[vfx.I('لا تشاركون في'),vfx.R('الهاشتاق')]),(2.0,4.6,[vfx.I('محد له'),vfx.R('دخل فينا')])]
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','30','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for i in range(N):
    t=i/30; f=fr[i].astype(np.float32)/255
    z=1+0.035*t/(N/30); M=np.array([[z,0,OW/2*(1-z)],[0,z,OH*0.4*(1-z)]],np.float32)
    f=cv2.warpAffine(f,M,(OW,OH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    beam=vfx.beam_mask(t); f+=beam[...,None]*np.array([0.05,0.05,0.045],np.float32)
    DUST.draw(f,t,(0,0),OW,beam)
    f=vfx.bloom(f); f=vfx.palette_grade(f,0); f=vfx.chroma(f)
    vfx.draw_captions(f,caps,t)
    f=f*1.03+0.006+grain[i%6][...,None]*0.022
    ff.stdin.write((np.clip(f,0,1)*255+0.5).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print('duo',N)
