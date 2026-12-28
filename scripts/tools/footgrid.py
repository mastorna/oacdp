# footgrid.py OUT.png PDF... : left part of each footer (where "Illustration N" is), 3 columns
import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; ns=[int(x) for x in sys.argv[2:]]
tiles=[]
for n in ns:
    im=Image.open(f'/home/claude/work/web/page-{n:03d}.png').convert('L'); w,h=im.size
    c=im.crop((0,int(h*0.90),int(w*0.5),h)); c=c.resize((380,int(380*c.height/c.width)))
    t=Image.new('L',(380,c.height+16),255); t.paste(c,(0,16)); ImageDraw.Draw(t).text((4,2),f'PDF {n}',fill=0); tiles.append(t)
cols=3; th=max(t.height for t in tiles); rows=(len(tiles)+cols-1)//cols
s=Image.new('L',(cols*385,rows*th),255)
for i,t in enumerate(tiles): s.paste(t,((i%cols)*385,(i//cols)*th))
s.save(out)
