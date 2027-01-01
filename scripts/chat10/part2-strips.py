# Enlarged crops of the lines whose numbers the second reading missed: finds each by row order on the page
import yaml,glob,numpy as np
from PIL import Image,ImageOps,ImageDraw
need={}
for s in('engine','fuel','electrical'):
    for e in yaml.safe_load(open(f'/home/claude/oacdp/data/refinements/type2-{s}.yml'))['entries']:
        for f in e.get('flags') or []: need.setdefault((e['book'],e['scan'],e['page']),[]).append(f.split(':')[0])
D={'m':'02','k':'03','e':'09'}; tiles=[]
for (b,sc,pg),nums in need.items():
    im=Image.open(glob.glob(f'img/{b}-{D[sc[0]]}/p-{sc[1:]}.*')[0]).convert('L'); w,h=im.size
    odd=int(pg.split()[1])%2; x=im.crop((0,0,w//2,h) if odd else (w//2-10,0,w,h)).crop((0,110,640,h-90))
    a=np.asarray(ImageOps.autocontrast(x,cutoff=1)); ink=(a[:,170:600]<110).sum(1)>2; keep=[];g=0
    for y in range(a.shape[0]):
        if ink[max(0,y-3):y+4].any(): keep.append(y);g=0
        else:
            g+=1
            if g<4: keep.append(y)
    tiles.append((b[-4:]+' '+pg+': '+', '.join(nums),Image.fromarray(a[keep])))
print(len(tiles)); i=n=0
while i<len(tiles):
    S=Image.new('L',(1960,1960),255);d=ImageDraw.Draw(S)
    for c in range(3):
        y=0
        while i<len(tiles) and y+tiles[i][1].height+44<1960:
            l,t=tiles[i]; d.text((c*655,y),l[:72],fill=0,font_size=16); d.text((c*655,y+18),l[72:144],fill=0,font_size=16); S.paste(t,(c*655,y+38)); y+=t.height+44; i+=1
    S.save(f'strip{n}.png'); n+=1
print(n)
