import json,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
from leaders63 import raster
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
for n in map(int,sys.argv[1:]):
    d=json.load(open(f'drawings-before-qa1b/pdf-{n:03d}.json')); ink=raster(d); im=Image.fromarray(np.where(ink[...,None],[150,150,150],[255,255,255]).astype('uint8')); g=ImageDraw.Draw(im)
    for i,o in enumerate(json.load(open(f'q63/l-{n:03d}.json'))):
        if not o['pts']: g.ellipse([o['x']-40,o['y']-40,o['x']+40,o['y']+40],outline='red',width=6); continue
        c=[(220,0,0),(0,90,220),(0,150,0),(200,0,200),(210,120,0)][i%5]; p=[tuple(q) for q in o['pts']]; g.line(p,fill=c,width=7); x,y=p[-1]; g.ellipse([x-9,y-9,x+9,y+9],fill=c); g.text((x+10,y-34),o['k'],fill=c,font=F)
    im.resize((2000,int(2000*im.height/im.width))).save(f'/tmp/bd/l{n:03d}.png')
