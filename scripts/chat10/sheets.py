# Two spreads per sheet, blank rows and side margins squeezed out.
import sys,glob,os
import numpy as np
from PIL import Image,ImageOps,ImageDraw
src,pre=sys.argv[1:3]
S=0.98
def page(im):
    a=np.asarray(ImageOps.autocontrast(im,cutoff=1)); h,w=a.shape
    ink=(a<110)
    ink[:, :70]=0; ink[:, -25:]=0
    rows=ink.sum(1)>3
    keep=[];gap=0
    for y in range(h):
        if rows[max(0,y-3):y+4].any(): keep.append(y);gap=0
        else:
            gap+=1
            if gap<=9: keep.append(y)
    a=a[keep][:, 40:w-15]
    return Image.fromarray(a)
fs=sorted(glob.glob(src+'/p-*'))[1:]
for k in range(0,len(fs),2):
    ps=[]
    for f in fs[k:k+2]:
        im=Image.open(f).convert('L');w,h=im.size
        n=os.path.basename(f)[2:5]
        if w<1700: ps.append((n,page(im)));continue
        ps+= [(n+'L',page(im.crop((0,0,w//2+10,h)))),(n+'R',page(im.crop((w//2-10,0,w,h))))]
    cols=[ps[0::2],ps[1::2]] if len(ps)>2 else [[p] for p in ps]
    W=[max(p.size[0] for _,p in c) for c in cols]; H=max(sum(p.size[1]+26 for _,p in c) for c in cols)
    sh=Image.new('L',(sum(W)+20,H),255);d=ImageDraw.Draw(sh);x=0
    for c,cw in zip(cols,W):
        y=0
        for n,p in c:
            d.text((x+5,y+2),n,fill=0,font_size=20); sh.paste(p,(x,y+24)); y+=p.size[1]+26
        x+=cw+20
    sh.save(f'sheets/{pre}{k//2:02d}.png'); print(pre,k//2,sh.size,[n for n,_ in ps])
