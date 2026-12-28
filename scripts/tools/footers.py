# footers.py OUT.png PDF... : stack the bottom 10% of each page (web images), labelled
import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; ns=[int(x) for x in sys.argv[2:]]
tiles=[]
for n in ns:
    im=Image.open(f'/home/claude/work/web/page-{n:03d}.png').convert('L'); w,h=im.size
    c=im.crop((0,int(h*0.91),w,h)).resize((900,int(900*h*0.09/w)))
    t=Image.new('L',(900,c.height+22),255); t.paste(c,(0,22)); ImageDraw.Draw(t).text((4,4),f'PDF {n}',fill=0); tiles.append(t)
H=sum(t.height for t in tiles); s=Image.new('L',(900,H),255); y=0
for t in tiles: s.paste(t,(0,y)); y+=t.height
s.save(out)
