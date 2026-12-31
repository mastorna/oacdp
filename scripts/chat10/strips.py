import sys,re,yaml,glob
import numpy as np
from PIL import Image,ImageOps,ImageDraw
need={}
for s in('rear-axle','front-axle'):
    for e in yaml.safe_load(open(f'/home/claude/oacdp/data/refinements/type2-{s}.yml'))['entries']:
        if e.get('flags') and any('Tess' in f for f in e['flags']): need.setdefault((e['book'],e['scan'],e['page']),0)
tiles=[]
for (b,sc,pg) in need:
    d={'h':'05','v':'04'}[sc[0]]; im=Image.open(glob.glob(f'img/{b}-{d}/p-{sc[1:]}.*')[0]).convert('L'); w,h=im.size
    odd=int(pg.split()[1])%2; x=im.crop((0,0,w//2,h) if odd else (w//2,0,w,h))
    x=x.crop((60,140,(640 if b[-4:]=="4061" else 660),h-120)); a=np.asarray(ImageOps.autocontrast(x,cutoff=1)); ink=(a[:,30:480]<110).sum(1)>2
    keep=[];g=0
    for y in range(a.shape[0]):
        if ink[max(0,y-3):y+4].any(): keep.append(y);g=0
        else:
            g+=1
            if g<4: keep.append(y)
    t=Image.fromarray(a[keep]); tiles.append((b[-4:]+' '+pg,t.resize((int(t.width*1.0),int(t.height*1.0)))))
print(len(tiles)); i=0;n=0
while i<len(tiles):
    cols=[];
    for c in range(3):
        y=0;col=[]
        while i<len(tiles) and y+tiles[i][1].height<1900: col.append((y,tiles[i]));y+=tiles[i][1].height+24;i+=1
        cols.append(col)
    S=Image.new('L',(1960,1920),255);D=ImageDraw.Draw(S)
    for c,col in enumerate(cols):
        for y,(l,t) in col: D.text((c*655,y),l,fill=0,font_size=18);S.paste(t,(c*655,y+20))
    S.save(f'strip{n}.png');n+=1
print(n)
