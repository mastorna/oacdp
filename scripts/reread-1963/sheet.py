# sheet.py P… : two squeezed pages side by side, page number on top
import sys; sys.path.insert(0,'/home/claude/work/c6')
from img import page
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy import ndimage as nd
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
def sq(n):
    im=page(n).convert('L'); w,h=im.size; im=im.resize((1500,int(h*1500/w)),Image.LANCZOS); a=np.array(im); H,W=a.shape
    b=a<140; lab,k=nd.label(b); keep=np.zeros(k+1,bool)
    for i,s in enumerate(nd.find_objects(lab),1):
        hh=s[0].stop-s[0].start; ww=s[1].stop-s[1].start
        keep[i]=7<=hh<=36 and 3<=ww<=54 and s[1].start>75 and s[1].stop<W-60
    m=keep[lab]; ink=nd.binary_dilation(m.sum(1)>4,iterations=5); rows=[];run=0
    for y in range(H):
        run=0 if ink[y] else run+1
        if run<=2: rows.append(y)
    o=a[rows]; c=np.where(m.sum(0)>3)[0]; return Image.fromarray(o[:,max(0,c[0]-10):c[-1]+15])
P=list(map(int,sys.argv[1:]))
for i in range(0,len(P),2):
    ims=[(n,sq(n)) for n in P[i:i+2]]
    S=Image.new('L',(sum(x.width for _,x in ims)+20*len(ims),max(x.height for _,x in ims)+36),255); X=0
    for n,x in ims: S.paste(x,(X,36)); ImageDraw.Draw(S).text((X+5,0),f'PDF {n}',0,font=F); X+=x.width+20
    S.save(f's{P[i]}.png'); print(P[i],S.size)
