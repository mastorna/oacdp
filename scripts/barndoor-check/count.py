# how far is each coloured shape from the end of its key's leader line? old tracing vs new
import json,io,sys,cairosvg,numpy as np
from PIL import Image
P=[2,18,30,34,38,48,56,66,80,136,148,186,194,426,436,452,462]; T=[0]*6
def ras(d,p,W,H): 
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path d="{p}"/></svg>'
    return np.array(Image.open(io.BytesIO(cairosvg.svg2png(s.encode(),output_width=int(W),output_height=int(H)))))[:,:,3]>90
for n in P:
    a=json.load(open(f'bd-before/pdf-{n:03d}.json'));b=json.load(open(f'bd-drawings/pdf-{n:03d}.json'))
    fb,fa=b['frame'],a['frame']; e=1; o=dict.fromkeys(('wrong','ok','none'),0); nb=[]
    for k,pts in b['ends'].items():
        for lab,d,f,q in(('old',a,fa,1),('new',b,fb,e)):
            if k not in d['parts']: 
                if lab=='old': o['none']+=1
                continue
            C=f['crop'];s=f['scale']; W,H=(C[2]-C[0])*s,(C[3]-C[1])*s; m=ras(d,d['parts'][k],W,H); ys,xs=np.nonzero(m); best=[]
            for x,y in pts:
                X=(x/fb['scale']+fb['crop'][0])/e; Y=(y/fb['scale']+fb['crop'][1])/e; X=(X*q-C[0])*s; Y=(Y*q-C[1])*s
                dist=np.hypot(xs-X,ys-Y).min()/s/q if len(xs) else 999
                best.append(dist)
            far=min(best)
            if lab=='old': o['wrong' if far>25 else 'ok']+=1
            elif max(best)>25: nb.append((k,[round(v) for v in best]))
    print(n,o,'new far:',nb); T[0]+=o['wrong'];T[1]+=o['ok'];T[2]+=o['none'];T[3]+=len(b['ends']);T[4]+=len(b['parts'])
print('old wrong',T[0],'ok',T[1],'none',T[2],'keys',T[3],'new shapes',T[4])
