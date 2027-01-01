# 1963 drawings: how many keys light up only their own leader line (a thin stroke), not a part?
import json,glob,io,re,cairosvg,numpy as np
from PIL import Image
from scipy import ndimage
T=[0,0,0]; rows=[]
for f in sorted(glob.glob('drawings/pdf-*.json')):
    d=json.load(open(f)); thin=[]
    for k,p in d['parts'].items():
        x0,y0,x1,y1=d['boxes'][k]; w,h=max(4,x1-x0),max(4,y1-y0)
        m=np.array(Image.open(io.BytesIO(cairosvg.svg2png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}"><path d="{p}"/></svg>'.encode(),output_width=int(w),output_height=int(h)))))[:,:,3]>90
        lab,n=ndimage.label(m,np.ones((3,3))); th=True
        for i,s in enumerate(ndimage.find_objects(lab),1):
            c=lab[s]==i; L=np.hypot(*c.shape)
            if c.sum()<12: continue
            ys,xs=np.nonzero(c); ev=np.linalg.eigvalsh(np.cov(np.stack([xs,ys]))) if len(xs)>3 else [0,1]
            if not(4*max(ev[0],0)**.5<9 and L>18): th=False;break
        if th: thin.append(k)
    nf=d['stats']['keys_found']; T[0]+=nf;T[1]+=len(d['parts']);T[2]+=len(thin); rows.append((d['slug'],nf,len(d['parts']),len(thin)))
print('keys, shapes, line only',T); print(rows)
