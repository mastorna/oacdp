# add the outer outline of rings, washers and nuts: every small outline that encloses a leader's end
# (and no other key's end). writes ends-auto.txt (page key [[x,y]..]) for applyends.py
import sys,json,numpy as np
from scipy import ndimage
from suggest import comps
try: A=json.load(open('auto.json'))
except Exception: A={}
for n in map(int,sys.argv[1:]):
    sp,b,lab,sz,ob=comps(n); ends=[(k,x*b,y*b) for k,p in sp['ends'].items() for x,y in p]; res={}
    lim=190*b if b==1 else 170*b
    for i,s in enumerate(ob,1):
        H=s[0].stop-s[0].start; W=s[1].stop-s[1].start
        if sz[i]<40 or np.hypot(H,W)>lim: continue
        inb=[(k,x,y) for k,x,y in ends if s[1].start<=x<s[1].stop and s[0].start<=y<s[0].stop]
        if not inb: continue
        m=ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(lab[s]==i,6),iterations=4))[6:-6,6:-6]
        ins={k for k,x,y in inb if m[y-s[0].start,x-s[1].start]}
        if len(ins)!=1: continue
        k=ins.pop(); Y0=max(0,s[0].start-15); X0=max(0,s[1].start-15)
        win=lab[Y0:s[0].stop+15,X0:s[1].stop+15]; best=None
        ys,xs=np.nonzero(win==i)
        for y,x in list(zip(ys,xs))[::max(1,len(ys)//150)]:
            y+=Y0;x+=X0; w=lab[max(0,y-15):y+16,max(0,x-15):x+16]; ids,c=np.unique(w[w>0],return_counts=True)
            if ids[c.argmax()]==i:
                mg=c.max()-np.sort(c)[-2] if len(c)>1 else 999
                if best is None or mg>best[0]: best=(mg,[int(round(x/b)),int(round(y/b))])
        if best: res.setdefault(k,[]).append(best[1])
    A[str(n)]=res; print(n,{k:len(v) for k,v in res.items()})
json.dump(A,open('auto.json','w'))
