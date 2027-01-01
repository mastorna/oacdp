import json,glob,re,numpy as np
M={}
for f in sorted(glob.glob('drawings/pdf-*.json')):
    n=int(re.search(r'(\d+)\.json',f)[1]); d=json.load(open(f)); C=d['frame']['crop']; s=d['frame']['scale']; w,h=(C[2]-C[0])*s,(C[3]-C[1])*s
    L=np.array([l[1:3] for l in d['labels']]+[[b[i],b[i+1]] for b in d['boxes'].values() for i in(0,2)],float); x0,y0=np.maximum(0,L.min(0)-60);x1,y1=np.minimum([w,h],L.max(0)+60)
    W=1900; H=W*(y1-y0)/(x1-x0)
    if H>1900: W=int(1900*1900/H)
    if n==60: W=1680
    M[n]=dict(x0=float(x0),y0=float(y0),x1=float(x1),y1=float(y1),W=W,s=s)
json.dump(M,open('q63/meta.json','w'))
