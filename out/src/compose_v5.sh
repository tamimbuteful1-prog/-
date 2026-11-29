set -e
cd /tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad
U=/root/.claude/uploads/a41868e3-2023-548a-adea-5630c7dd912e; VO=$U/7f0ac8eb-________.mp3
read I <<< $(ffprobe -v error -show_entries format=duration -of csv=p=0 build/intro_v4.mp4)
S0=4.88
eval $(python3 -c "
I=$I; S0=$S0; A=101.9; D=5.05; B=106-A
o1=I-0.6; l1=I+(A-S0)-0.6; o2=l1-0.5; l2=l1+D-0.5; o3=l2-0.5; tot=l2+B-0.5
print(f'A={A} O1={o1:.3f} O2={o2:.3f} O3={o3:.3f} TOT={tot:.3f} M1={int(o1*1000)} M2={int(o2*1000)}')")
ffmpeg -v error -y -i build/intro_v4.mp4 -i build/desk_v4.mp4 -i build/duo_v.mp4 -i build/lina.wav -i "$VO" -i build/duo_a.wav -filter_complex \
"[1:v]scale=1080:1920:flags=lanczos,setsar=1,split[d1][d2];[d1]trim=$S0:$A,setpts=PTS-STARTPTS[da];[d2]trim=$A:106,setpts=PTS-STARTPTS[db];\
[0:v]setsar=1[i0];[2:v]setsar=1[du];\
[i0][da]xfade=transition=fade:duration=0.6:offset=$O1[x1];[x1][du]xfade=transition=fade:duration=0.5:offset=$O2[x2];[x2][db]xfade=transition=fade:duration=0.5:offset=$O3,format=yuv420p[v];\
[3:a]loudnorm=I=-16:TP=-1.5,aresample=48000,afade=t=out:st=$O1:d=0.8[la];[4:a]atrim=start=$S0,asetpts=PTS-STARTPTS,aresample=48000,adelay=$M1|$M1[va];[5:a]adelay=$M2|$M2[da2];[la][va][da2]amix=inputs=3:normalize=0:duration=longest[a]" \
-map "[v]" -map "[a]" -t $TOT -c:v libx264 -preset fast -crf 24 -maxrate 7M -bufsize 14M -c:a aac -b:a 192k -movflags +faststart /home/user/-/out/abuy_hayati_v5.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 /home/user/-/out/abuy_hayati_v5.mp4; ls -la /home/user/-/out/abuy_hayati_v5.mp4
