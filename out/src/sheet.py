import sys,glob
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user--/a41868e3-2023-548a-adea-5630c7dd912e/scratchpad/'
fs=sorted(glob.glob(S+'assets/*.png'))
W,H=360,300;cols=5;rows=(len(fs)+cols-1)//cols
sh=Image.new('RGB',(cols*W,rows*H),(40,70,110)); d=ImageDraw.Draw(sh)
for i,f in enumerate(fs):
  im=Image.open(f).convert('RGBA'); im.thumbnail((W-10,H-25))
  x=(i%cols)*W+5;y=(i//cols)*H+20; sh.paste(im,(x,y),im); d.text((x,y-16),f.split('/')[-1],fill='white')
sh.save(S+'build/assets_sheet.jpg')
