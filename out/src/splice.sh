set -e
cd /tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad
export SCALE=0.6667 CLUTTER=light NOFADEIN=1
python3 code/render3.py build/seg_a.mp4 26 60
python3 code/render3.py build/seg_b.mp4 101.5 106
ffmpeg -v error -y -i build/desk_v4.mp4 -i build/seg_a.mp4 -i build/seg_b.mp4 -filter_complex \
"[0:v]split[o1][o2];[o1]trim=start_frame=0:end_frame=780,setpts=PTS-STARTPTS[p1];[o2]trim=start_frame=1800:end_frame=3045,setpts=PTS-STARTPTS[p3];\
[1:v]setpts=PTS-STARTPTS[p2];[2:v]setpts=PTS-STARTPTS[p4];[p1][p2][p3][p4]concat=n=4:v=1:a=0[v]" -map "[v]" -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p build/desk_v5.mp4
sed -e 's#build/desk_v4.mp4#build/desk_v5.mp4#; s#abuy_hayati_v5.mp4#abuy_hayati_v6.mp4#g' build/compose_v5.sh > build/compose_v6.sh
bash build/compose_v6.sh
echo ALLDONE
