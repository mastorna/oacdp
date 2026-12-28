import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; ns=[int(x) for x in sys.argv[2:]]; W=140
tiles=[]
for n in ns:
    im=Image.open(f'/home/claude/work/web/page-{n:03d}.png').convert('L'); im.thumbnail((W,W*1.45))
    t=Image.new('L',(W,int(W*1.42)+14),255); t.paste(im,(0,14)); ImageDraw.Draw(t).text((2,1),str(n),fill=0); tiles.append(t)
cols=10; rows=(len(tiles)+cols-1)//cols; th=tiles[0].height
s=Image.new('L',(cols*(W+4),rows*th),180)
for i,t in enumerate(tiles): s.paste(t,((i%cols)*(W+4),(i//cols)*th))
s.save(out)
