import re,subprocess,json,sys
sys.path.insert(0,'/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/code')
f='/root/.claude/uploads/a41868e3-2023-548a-adea-5630c7dd912e/7f0ac8eb-________.mp3'
out=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=noise=-35dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r'silence_start: ([0-9.]+)',out)]; se=[float(x) for x in re.findall(r'silence_end: ([0-9.]+)',out)]
DUR=101.877
chunks=[]; t=0.0
for a,b in zip(ss,se):
    if a>t: chunks.append((t,a))
    t=b
if t<DUR: chunks.append((t,DUR))
speech=sum(b-a for a,b in chunks)
from scene import VO
phr=[p for _,p in VO if not p.startswith('[')]
words=[len(p.split()) for p in phr]; total=sum(words)
def time_of(frac):  # fraction of speech -> absolute time
    target=frac*speech; acc=0
    for a,b in chunks:
        if acc+(b-a)>=target: return a+(target-acc)
        acc+=b-a
    return DUR
starts=[]; cum=0
for p,w in zip(phr,words):
    tt=time_of(cum/total)
    near=min([a for a,b in chunks],key=lambda a:abs(a-tt))
    starts.append(near if abs(near-tt)<0.8 else tt); cum+=w
for s,p in zip(starts,phr): print(f'{s:6.2f}  {p}')
json.dump([[round(s,2),p] for s,p in zip(starts,phr)],open('/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/build/vo_times.json','w'),ensure_ascii=False)
