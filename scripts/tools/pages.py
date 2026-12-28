# pages.py OUT.png PDF... : whole pages, small, 4 columns
import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; ns=[int(x) for x in sys.argv[2:]]
W=300; tiles=[]
for n in ns:
    im=Image.open(f'/home/claude/work/web/page-{n:03d}.png').convert('L'); im.thumbnail((W,W*1.5))
    t=Image.new('L',(W,int(W*1.45)+16),255); t.paste(im,(0,16)); ImageDraw.Draw(t).text((4,2),f'PDF {n}',fill=0); tiles.append(t)
cols=4; rows=(len(tiles)+cols-1)//cols; th=tiles[0].height
s=Image.new('L',(cols*(W+6),rows*th),200)
for i,t in enumerate(tiles): s.paste(t,((i%cols)*(W+6),(i//cols)*th))
s.save(out)
