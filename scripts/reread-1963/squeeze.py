import sys; sys.path.insert(0,'/home/claude/work/c6')
from img import page
from PIL import Image
import numpy as np
from scipy import ndimage as nd
for n in map(int,sys.argv[1:]):
    im=page(n).convert('L'); w,h=im.size; im=im.resize((1700,int(h*1700/w)),Image.LANCZOS); a=np.array(im); H,W=a.shape
    b=a<140; lab,k=nd.label(b); sl=nd.find_objects(lab); keep=np.zeros(k+1,bool)
    for i,s in enumerate(sl,1):
        hh=s[0].stop-s[0].start; ww=s[1].stop-s[1].start
        keep[i]=8<=hh<=40 and 3<=ww<=60 and s[1].start>90 and s[1].stop<W-60
    ink=keep[lab].sum(1)>4
    ink=nd.binary_dilation(ink,iterations=7)
    # keep at most 10 blank lines in a run
    rows=[];run=0
    for y in range(H):
        run=0 if ink[y] else run+1
        if run<=4: rows.append(y)
    out=a[rows]; 
    m=keep[lab].any(0).nonzero()[0]; out=out[:,max(0,m[0]-10):m[-1]+15]
    H2=out.shape[0]; print(n,out.shape)
    if H2>1720:
        c=H2//2; Image.fromarray(out[:c+30]).save(f'q{n}a.png'); Image.fromarray(out[c-30:]).save(f'q{n}b.png')
    else: Image.fromarray(out).save(f'q{n}a.png')
