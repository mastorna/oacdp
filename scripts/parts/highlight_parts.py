#!/usr/bin/env python3
"""Give each number of the 1963 drawings the part at the end of its leader line.

    python3 scripts/parts/highlight_parts.py DRAWINGS_DIR WORK_DIR OUT_DIR [PDF_PAGE ...]

Run leader_ends.py first. A key gets the outline its line ends in or points at, when that
outline is its alone; an outline that several lines reach stays plain. Hand corrections are
in data/parts/vw-tpl-1963-08/drawing-highlights.txt (format explained there). Needs numpy,
scipy, scikit-image, cairosvg, pillow. PDF 741 is a text page and is copied as it is."""
import json,sys,os,re,glob,shutil,numpy as np
from scipy import ndimage
from trace_drawing import path_for
from leader_ends import raster,digits_of,S3
HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../data/parts/vw-tpl-1963-08/drawing-highlights.txt')
def hand():
    H={};p=None
    for l in open(HERE):
        t=l.split('#')[0].split()
        if not t: continue
        if t[0]=='P': p=int(t[1]); H[p]={'no_shape':[],'shapes':{},'ends':{},'off':[]}; continue
        c=lambda q:[int(v) for v in q.split(',')]
        k=lambda q:q.replace('_',' ')
        if t[0]=='no': H[p]['no_shape']+=[k(q) for q in t[1:]]
        elif t[0]=='sh': H[p]['shapes'].setdefault(k(t[1]),[]).extend(c(q) for q in t[2:])
        elif t[0]=='end': H[p]['ends'].setdefault(k(t[1]),[]).extend(c(q) for q in t[2:])
        elif t[0]=='off': H[p]['off']+=[c(q) for q in t[1:]]
        elif t[0]=='drop': H[p].setdefault('drop',[]).append([k(t[1]),*c(t[2])])
        elif t[0]=='ren': H[p].setdefault('ren',[]).append([k(t[1]),*c(t[2]),k(t[3])])
        elif t[0]=='noline': H[p].setdefault('noline',[]).extend(k(q) for q in t[1:])
        elif t[0]=='nofill': H[p]['nofill']=1
        elif t[0]=='max': H[p]['max']=int(t[1])
        else: raise SystemExit(l)
    return H
HAND=hand()
def work(n):
    d=json.load(open(f'{SRC}/pdf-{n:03d}.json')); s=d['frame']['scale']; ink=raster(d); Hh,Ww=ink.shape
    hd=HAND.get(n,{}); labs=[l for l in d['labels'] if 0<=l[1]/s<Ww and 0<=l[2]/s<Hh]
    for k,x,y in hd.get('drop',[]): labs=[l for l in labs if not(str(l[0])==str(k) and abs(l[1]/s-x)<45 and abs(l[2]/s-y)<45)]
    # a printed number the digit reader misread
    LJ=json.load(open(f'{WORK}/l-{n:03d}.json'))
    for k,x,y,k2 in hd.get('ren',[]):
        l=min((l for l in labs if str(l[0])==k),key=lambda l:abs(l[1]/s-x)+abs(l[2]/s-y)); l[0]=k2
        o=min((o for o in LJ if o['k']==k),key=lambda o:abs(o['x']-x)+abs(o['y']-y)); o['k']=k2
    Lr=[o for o in LJ if any(str(l[0])==o['k'] and abs(l[1]/s-o['x'])<2 and abs(l[2]/s-o['y'])<2 for l in labs)]
    dg,box=digits_of(ink,[(o['k'],o['x'],o['y']) for o in Lr])
    # hand-read ends: replace the line nearest to the given number; [x,y] or [x,y,labelx,labely]
    fixed=set()
    for k,pts in (hd.get('ends') or {}).items():
        c=[o for o in Lr if o['k']==str(k)]; assert c,(n,k)
        for p in pts:
            free=[o for o in c if id(o) not in fixed]
            if not free: break
            o=min(free,key=lambda o:np.hypot(o['x']-(p[2] if len(p)>2 else p[0]),o['y']-(p[3] if len(p)>2 else p[1]))); fixed.add(id(o)); o['hand']=p[:2]
    # cut the lines out of the drawing
    lead=np.zeros(ink.shape,np.int32); base=ink&~dg
    for i,o in enumerate(Lr,1):
        if not o['pts'] or (o.get('hand') and str(o['k']) in map(str,hd.get('keep_line',[]))): continue
        P=o['pts']
        for (x0,y0),(x1,y1) in zip(P,P[1:]):
            L=np.hypot(x1-x0,y1-y0)
            if L<4: continue
            dx,dy=(x1-x0)/L,(y1-y0)/L; t=np.arange(-6,L+3,1.); off=np.arange(-10,11)
            X=np.rint(x0+t[:,None]*dx-off*dy).astype(int).clip(0,Ww-1);Y=np.rint(y0+t[:,None]*dy+off*dx).astype(int).clip(0,Hh-1); G=base[Y,X]
            on=~(G[:,:4].any(1)|G[:,17:].any(1)); m=np.zeros(G.shape,bool); m[:,5:16]=True; m&=on[:,None]; 
            sel=m&G; lead[Y[sel],X[sel]]=i
    lead=np.where(base,lead,0)
    for _ in range(2):      # the line's own edge pixels
        g=ndimage.grey_dilation(lead,size=3); lead=np.where((lead==0)&base&(g>0)&(ndimage.uniform_filter((base&(lead==0)).astype('f4'),5)<.30),g,lead)
    part=base&(lead==0)
    lab,N=ndimage.label(part,S3); sz=np.bincount(lab.ravel(),minlength=N+1); ob=[None]+ndimage.find_objects(lab)
    diag=np.array([0]+[np.hypot(o[0].stop-o[0].start,o[1].stop-o[1].start) for o in ob[1:]])
    hull={}
    def H(c):
        if c not in hull:
            o=ob[c]; m=np.pad(lab[o]==c,8)
            m=ndimage.binary_closing(m,iterations=3) if diag[c]<1500 else m
            hull[c]=ndimage.binary_fill_holes(m)[8:-8,8:-8]
        return hull[c]
    lin={}
    def line(c):
        # a straight thin stroke: (one tip, other tip), else None
        if c in lin: return lin[c]
        lin[c]=None
        if 14<=diag[c]<700 and sz[c]/diag[c]<8.5:
            ys,xs=np.nonzero(lab[ob[c]]==c); ys=ys+ob[c][0].start; xs=xs+ob[c][1].start; C=np.cov(np.stack([xs,ys])); ev,V=np.linalg.eigh(C)
            if 4*max(ev[0],0)**.5<8 and ev[1]>9*max(ev[0],.3):
                t=(xs-xs.mean())*V[0,1]+(ys-ys.mean())*V[1,1]; a,b=t.argmin(),t.argmax(); lin[c]=((xs[a],ys[a]),(xs[b],ys[b]))
        return lin[c]
    def thin(c): return diag[c]>18 and line(c) is not None
    # broken print: loose strokes that carry a pointer line on
    used=set()
    for i,o in enumerate(Lr,1):
        if not o['pts'] or o.get('hand'): continue
        for _ in range(6):
            x,y=o['pts'][-1]; a=o['a']; best=None; x0,y0=int(x),int(y); w=lab[max(0,y0-40):y0+41,max(0,x0-40):x0+41]
            for c in np.unique(w[w>0]):
                if c in used or line(c) is None: continue
                (p,q)=line(c)
                for u,v in((p,q),(q,p)):
                    g=np.hypot(u[0]-x,u[1]-y); L2=np.hypot(v[0]-u[0],v[1]-u[1]); ga=np.arctan2(v[1]-u[1],v[0]-u[0]); dv=abs((ga-a+np.pi)%(2*np.pi)-np.pi); al=abs((np.arctan2(u[1]-y,u[0]-x)-a+np.pi)%(2*np.pi)-np.pi) if g>6 else 0
                    if L2<12 or np.hypot(v[0]-x,v[1]-y)<L2*.7: continue
                    if (g<13 and dv<2.2) or (g<38 and dv<.2 and al<.3):
                        if best is None or g<best[0]: best=(g,c,v,ga)
            if best is None: break
            _,c,v,ga=best; used.add(c); lead[lab==c]=i; lab[lab==c]=0; sz[c]=0; o['pts'].append([float(v[0]),float(v[1])]); o['a']=float(ga)
    usable=[c for c in range(1,N+1) if sz[c]>=60 and ob[c] and not thin(c)]
    U=np.zeros(N+1,bool);U[usable]=True
    Bx=np.array([[ob[c][0].start,ob[c][0].stop,ob[c][1].start,ob[c][1].stop] for c in usable]).reshape(-1,4)
    BIG=hd.get('max',1500)
    def pick(x,y,a):
        xi,yi=int(round(x)),int(round(y))
        cont=[]
        for c,b in zip(usable,Bx):
            if b[0]<=yi<b[1] and b[2]<=xi<b[3] and H(c)[yi-b[0],xi-b[2]]: cont.append((H(c).sum(),c))
        cont.sort(); c=cont[0][1] if cont else None
        h=None
        if a is not None:
            for r in range(0,120):
                for o in((0,-3,3,-6,6) if r<46 else (0,-5,5,-10,10)):
                    X=int(round(x+r*np.cos(a)-o*np.sin(a)));Y=int(round(y+r*np.sin(a)+o*np.cos(a)))
                    if 0<=X<Ww and 0<=Y<Hh and lab[Y,X] and U[lab[Y,X]]: h=lab[Y,X];break
                if h is not None: break
        if h is not None and r>=46 and c is not None: h=None
        if c is not None and (h is None or h==c or diag[c]<520 or diag[h]>diag[c]*.6): return c
        if h is not None: return h
        y0,x0=max(0,yi-22),max(0,xi-22); w=lab[y0:yi+23,x0:xi+23]; ys,xs=np.nonzero(w*U[w])
        if len(ys): j=np.argmin(np.hypot(ys+y0-yi,xs+x0-xi)); return w[ys[j],xs[j]]
        return c
    claim={}; ends={}
    nosh=set(map(str,hd.get('no_shape',[])))
    for o in Lr:
        if o.get('hand'): x,y=o['hand']; a=None
        elif o['pts']: x,y=o['pts'][-1]; a=o['a']
        else: continue
        ends.setdefault(o['k'],[]).append((x,y)); c=pick(x,y,a); o['c']=c
        if c: claim.setdefault(c,set()).add(o['k'])
    own={}
    for c,ks in claim.items():
        if len(ks)==1 and diag[c]<=BIG: own[c]=next(iter(ks))
    def at(x,y,ok=None):
        y0,x0=max(0,y-60),max(0,x-60); w=lab[y0:y+61,x0:x+61]; g=(w>0)&(sz[w]>=40)
        if ok is not None: g&=np.isin(w,list(ok))
        ys,xs=np.nonzero(g)
        if not len(ys): print('   !! nothing near',n,x,y); return None
        j=np.argmin(np.hypot(ys+y0-y,xs+x0-x)); return int(w[ys[j],xs[j]])
    for c in [c for c,k in own.items() if k in nosh]: del own[c]
    for x,y in hd.get('off',[]):
        c=at(x,y,own.keys())
        if c: own.pop(c)
    for k,pts in (hd.get('shapes') or {}).items():
        for x,y in pts:
            c=at(x,y)
            if c:
                oth=(claim.get(c,set())|({own[c]} if c in own else set()))-{str(k)}-nosh
                if oth and diag[c]>60: print('   ??',n,k,'takes an outline of',sorted(oth),'size',int(diag[c]))
                own[c]=str(k)
    # hatching, holes and inner lines inside a part belong to it
    clm=set(claim)
    order=sorted(own,key=lambda c:diag[c]); inner={}
    for c in order:
        if diag[c]>900: continue
        o=ob[c]; h=H(c); w=lab[o]
        for q in np.unique(w[h]):
            if q and q!=c and q not in clm and q not in own and q not in inner and diag[q]<diag[c]:
                oq=ob[q]; 
                if oq[0].start>=o[0].start and oq[0].stop<=o[0].stop and oq[1].start>=o[1].start and oq[1].stop<=o[1].stop and (h[w==q]).mean()>.95 and (w==q).sum()==sz[q]: inner[q]=own[c]
    own.update(inner)
    # broken print: loose pieces that lie within a part's own outline, and an outer outline round a piece of it
    from skimage.morphology import convex_hull_image
    handc=set(own)
    def cx(c):
        return convex_hull_image(lab[ob[c]]==c)
    free=[q for q in range(1,N+1) if sz[q]>=40 and q not in own and q not in clm]
    if not hd.get('nofill'):
        for _ in range(2):
            for c in sorted(own,key=lambda c:diag[c]):
                if diag[c]>800 or sz[c]<60: continue
                o=ob[c]; hc=None
                for q in list(free):
                    b=ob[q]; 
                    if b[0].start>=o[0].stop or b[0].stop<=o[0].start or b[1].start>=o[1].stop or b[1].stop<=o[1].start: continue
                    if diag[q]<=diag[c]:
                        if hc is None: hc=cx(c)
                        w=lab[o]==q
                        if (w&hc).sum()>=.93*sz[q]: own[q]=own[c]; free.remove(q)
                    elif diag[q]<1.5*diag[c] and diag[c]>30:
                        if (((lab[b]==c)&cx(q)).sum())>=.95*sz[c]: own[q]=own[c]; free.remove(q)
    for x,y in hd.get('off',[]):
        c=at(x,y,own.keys())
        if c and c not in handc: own.pop(c)
    # write: reuse the traced outlines where a shape is whole, trace again where it was cut
    tr=lambda x,y:(x*s,y*s)
    full=np.where(lead>0,N+1+lead,lab)
    dl,dn=ndimage.label(dg,S3); full=np.where(dg,N+len(Lr)+10+dl,full)
    M=int(full.max())+1; src=[{} for _ in range(0)]; subs={}; bad=set()
    for pi,p in enumerate([d['lines'],*d['parts'].values(),*d.get('leaders',{}).values()]):
        for sp in re.findall(r'M[^MZ]*Z',p):
            v=np.array(re.findall(r'-?[\d.]+',sp),float).reshape(-1,2)/s; xi=np.rint(v[:,0]).astype(int);yi=np.rint(v[:,1]).astype(int); ids=[]
            for ddx,ddy in((0,0),(1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0),(0,2),(0,-2)):
                ids.append(full[(yi+ddy).clip(0,Hh-1),(xi+ddx).clip(0,Ww-1)])
            ids=np.concatenate(ids); ids=ids[ids>0]
            if not len(ids): continue
            u,c=np.unique(ids,return_counts=True); b=int(u[c.argmax()])
            for q in u[c>1].tolist():
                if q!=b: bad|={q,b}
            subs.setdefault(b,{}).setdefault(pi,[]).append(sp)
    bad|={b for b,v in subs.items() if len(v)>1}
    fo=ndimage.find_objects(full)
    def path(i,thr):
        o=fo[i-1]
        if o is None: return ''
        m=full[o]==i
        if i not in bad and i in subs: return ''.join(next(iter(subs[i].values())))
        return path_for(m,(o[0].start,o[1].start),tr,thr) if m.sum()>=12 else ''
    lines=[];parts={};boxes={};leaders={}
    for i in range(1,M):
        if fo[i-1] is None: continue
        if i<=N:
            k=own.get(i); p=path(i,.5 if k else .42)
            if not p: continue
            if k is None: lines.append(p); continue
            parts[k]=parts.get(k,'')+p; o=fo[i-1]; b=[o[1].start*s,o[0].start*s,o[1].stop*s,o[0].stop*s]
            q=boxes.get(k); boxes[k]=b if q is None else [min(q[0],b[0]),min(q[1],b[1]),max(q[2],b[2]),max(q[3],b[3])]
        elif i<=N+1+len(Lr) and Lr[i-N-2]['k'] in hd.get('noline',[]): lines.append(path(i,.42))
        elif i<=N+1+len(Lr): k=Lr[i-N-2]['k']; leaders[k]=leaders.get(k,'')+path(i,.42)
        else: lines.append(path(i,.42))
    d['lines']=''.join(lines);d['parts']=parts;d['boxes']={k:[round(v) for v in b] for k,b in boxes.items()};d['leaders']={k:v for k,v in leaders.items() if v}
    d['labels']=labs; d['ends']={k:[[round(x*s,1),round(y*s,1)] for x,y in v] for k,v in ends.items()}
    d['stats'].update(shapes=len(parts),method="rings read by the digit tracer; each key's part found at the far end of its leader line (leader_ends.py, highlight_parts.py), checked by Claude on a coloured sheet")
    json.dump(d,open(f'{OUT}/pdf-{n:03d}.json','w'),separators=(',',':'),ensure_ascii=False)
    keys={str(l[0]) for l in labs}
    return dict(n=n,keys=len(keys),shapes=len(parts),none=sorted(keys-set(parts),key=lambda k:(len(k),k)),shared=[sorted(v) for v in claim.values() if len(v)>1],big=[sorted(v)[0] for c,v in claim.items() if len(v)==1 and diag[c]>BIG])
if __name__ == '__main__':
    SRC, WORK, OUT = sys.argv[1:4]
    os.makedirs(OUT, exist_ok=True)
    for n in map(int, sys.argv[4:] or [re.search(r'(\d+)\.json', f)[1] for f in sorted(glob.glob(f'{SRC}/pdf-*.json'))]):
        if n == 741:
            shutil.copy(f'{SRC}/pdf-741.json', OUT); continue
        r = work(n)
        print(n, f"{r['shapes']}/{r['keys']} none {r['none']} shared {r['shared']}", flush=True)
