import yaml,re
F='/home/claude/oacdp/data/parts/vw-5054/rings.yml'
s=open(F).read(); h=''.join(l for l in s.splitlines(True)[:next(i for i,l in enumerate(s.splitlines()) if l and not l.startswith('#'))])
d=yaml.safe_load(s)
E,p={},None; X={}
for l in open('ends2.txt'):
    l=l.strip()
    if not l or l[0]=='#': continue
    if l.startswith('P '): p=int(l[2:]); E[p]={}; continue
    k,r=l.split(' ',1)
    if k=='@': X.setdefault(p,{}).update(yaml.safe_load(r)); continue
    assert k not in E[p],(p,k)
    E[p][k]=[[int(v) for v in q.split()] for q in r.split(';')]
import json,os
AU=json.load(open('auto.json')) if os.path.exists('auto.json') else {}
import numpy as np
def snap(lab,sz,ob,b,x,y,p,k):
    # the outline nearest a hand-given point, as the point the tracer's own window picks it from
    x*=b;y*=b;Y0=max(0,y-60);X0=max(0,x-60); w=lab[Y0:y+61,X0:x+61]; ys,xs=np.nonzero(w); o=np.argsort(np.hypot(ys+Y0-y,xs+X0-x))
    i=next((w[ys[j],xs[j]] for j in o if sz[w[ys[j],xs[j]]]>=40),None); assert i is not None,(p,k,x,y)
    s=ob[i-1]; yy,xx=np.nonzero(lab[s]==i); yy=yy+s[0].start; xx=xx+s[1].start; o=np.argsort(np.hypot(yy-y,xx-x))[:4000:8]; best=None
    for j in o:
        q,r=yy[j],xx[j]; v=lab[max(0,q-15):q+16,max(0,r-15):r+16]; ids,c=np.unique(v[v>0],return_counts=True)
        if ids[c.argmax()]==i:
            m=int(c.max()-(np.sort(c)[-2] if len(c)>1 else 0))
            if best is None or m>best[0]: best=(m,[int(round(r/b)),int(round(q/b))])
    if not best: print('   hidden by a neighbour, skipped:',p,k,x//b,y//b); return None
    return best[1]
def find(p):
    for c in (d,d.get('pages',{})):
        if isinstance(c,dict):
            for k in (p,str(p)):
                if k in c: return c[k]
for p,e in E.items():
    r=find(p); L={}
    for k,*_ in r['labels']: L[k]=L.get(k,0)+1
    m=[k for k in L if k not in e]; x=[k for k in e if k not in L]; n=[(k,L[k],len(e[k])) for k in e if k in L and len(e[k])!=L[k]]
    print(p,len(r['labels']),'missing',m,'extra',x,'count differs',n)
    if m or x: continue
    r['ends']={k:e[k] for k in L}
    for o in ('shapes','no_shape'): r.pop(o,None)
    sh={k:list(v) for k,v in AU.get(str(p),{}).items() if k not in X.get(p,{}).get('skip',[])+X.get(p,{}).get('no_shape',[])}
    hand=X.get(p,{}).get('shapes',{})
    if hand:
        if 'enlarge' in X[p]: r['enlarge']=X[p]['enlarge']
        yaml.safe_dump
        from suggest import comps
        import suggest; suggest.R[p]=r; sp,b,lab,sz,ob=comps(p)
    for k,v in hand.items(): sh[str(k)]=sh.get(str(k),[])+[z for z in (snap(lab,sz,ob,b,*q,p,k) for q in v) if z]
    for a,b in X.get(p,{}).items():
        if a in('shapes','skip'): pass
        else: r[a]=b
    if sh: r['shapes']=sh
open(F,'w').write(h+yaml.safe_dump(d,default_flow_style=None,width=140,sort_keys=False))
