#!/usr/bin/env python3
"""Find where each number's leader line ends on the traced drawings of the 1963 book.

    python3 scripts/parts/leader_ends.py DRAWINGS_DIR WORK_DIR [PDF_PAGE ...]

Reads the traced drawings (pdf-NNN.json, outside git) and writes WORK_DIR/l-NNN.json:
for each ring, the line's corner points in the pixels of the cropped scan. A leader is a
thin straight stroke with paper on both sides; gaps in the print are bridged and bends
followed. highlight-parts.py then colours the part at each line's end."""
import json,io,sys,cairosvg,numpy as np
from PIL import Image
from scipy import ndimage
Image.MAX_IMAGE_PIXELS=None
def raster(d):
    C=d['frame']['crop']; w,h=C[2]-C[0],C[3]-C[1]; s=d['frame']['scale']
    p=''.join(f'<path d="{x}" fill-rule="evenodd"/>' for x in [d['lines'],*d['parts'].values(),*d.get('leaders',{}).values()])
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w*s} {h*s}">{p}</svg>'
    return np.array(Image.open(io.BytesIO(cairosvg.svg2png(svg.encode(),output_width=w,output_height=h))))[:,:,3]>110
S3=np.ones((3,3))
def digits_of(ink,labs):
    """ink of the printed numbers, blanked before the lines are followed"""
    lab,n=ndimage.label(ink,S3); ob=ndimage.find_objects(lab); m=np.zeros(ink.shape,bool); box=[]
    near=[[] for _ in labs]
    for i,s in enumerate(ob,1):
        H,W=s[0].stop-s[0].start,s[1].stop-s[1].start
        if H>52 or W>52 or H<9: continue
        cy,cx=(s[0].start+s[0].stop)/2,(s[1].start+s[1].stop)/2
        for j,(k,x,y) in enumerate(labs):
            if abs(cx-x)<16+11*len(k) and abs(cy-y)<17: near[j].append((i,s,H,W))
    for j,(k,x,y) in enumerate(labs):
        x0,y0,x1,y1=x-12*len(k),y-18,x+12*len(k),y+18
        for i,s,H,W in near[j]:
            if H>=20 or (H>=9 and abs((s[1].start+s[1].stop)/2-x)<9*len(k)): m[s]|=lab[s]==i; x0=min(x0,s[1].start);x1=max(x1,s[1].stop)
        box.append((x0,y0,x1,y1))
    return m,box
class L:
    def __init__(s,ink): s.ink=ink; s.h,s.w=ink.shape
    def at(s,x,y):
        x=np.rint(x).astype(int);y=np.rint(y).astype(int); ok=(x>=0)&(x<s.w)&(y>=0)&(y<s.h)
        r=np.zeros(x.shape,bool); r[ok]=s.ink[y[ok],x[ok]]; return r
    def prof(s,x,y,a,n,step=2.):
        """along a straight ray: on-line flag per step (ink at centre, clear on both sides), and ink flag"""
        t=np.arange(n)*step; dx,dy=np.cos(a),np.sin(a); X=x+t*dx;Y=y+t*dy
        off=np.arange(-9,10); G=s.at(X[:,None]-off*dy,Y[:,None]+off*dx)
        mid=G[:,7:12].any(1); sideL=G[:,0:4].any(1); sideR=G[:,15:19].any(1)
        return t,mid,mid&~sideL&~sideR,G
    def run(s,x,y,a,maxn=900):
        """length (px) of the line that starts here and goes straight on"""
        t,mid,on,G=s.prof(x,y,a,maxn)
        last=-1;gap=0;good=0;score=0
        for i in range(len(t)):
            if on[i]:
                good+=1;gap=0; score+=1
                if good>=1: last=i if good>=4 or last>=0 and i-last<=3 else last
            else:
                good=0;gap+=1
                if not mid[i] and gap>=7 and last>=0:
                    # a break in the print: the line goes on further along, with only paper between
                    nx=np.nonzero(mid[i:i+36])[0]
                    if len(nx) and on[i+nx[0]:i+nx[0]+10].sum()>=8: continue
                if gap>(7 if not mid[i] else 22): break
        return (t[last] if last>=0 else 0),score
    def refine(s,x,y,a,ln):
        best=(0,a,x,y)
        for da in np.radians(np.arange(-3,3.01,.25)):
            for o in(-4,-2,0,2,4):
                X,Y=x-o*np.sin(a),y+o*np.cos(a); l,c=s.run(X,Y,a+da,int(min(900,ln/2+120)))
                # the centre of the line, not its edge
                if c>0:
                    t,mid,on,G=s.prof(X,Y,a+da,max(4,int(l/2))); w=G[on]; cen=w[:,8:11].mean() if len(w) else 0
                    q=c*(.5+cen)
                    if q>best[0]: best=(q,a+da,X,Y)
        _,a,x,y=best; l,c=s.run(x,y,a); return x,y,a,l,c
def follow(T,k,x,y,bx):
    """from a printed number: its line(s). returns [(points..)] as polylines"""
    x0,y0,x1,y1=bx; C=[]
    for a in np.radians(np.arange(0,360,1.5)):
        ca,sa=np.cos(a),np.sin(a)
        # leave the number's box
        tx=((x1-x) if ca>0 else (x-x0))/max(1e-6,abs(ca)); ty=((y1-y) if sa>0 else (y-y0))/max(1e-6,abs(sa)); r=min(tx,ty)
        for o in(-10,-5,0,5,10):
            X=x+r*ca-o*sa;Y=y+r*sa+o*ca
            t,mid,on,G=T.prof(X,Y,a,26)
            w=np.nonzero(on)[0]
            if not len(w) or (mid[:w[0]].sum()>2): continue
            st=w[0]*2.
            if on[w[0]:w[0]+7].sum()<5: continue
            l,c=T.run(X+st*ca,Y+st*sa,a)
            if l>=16: C.append((c-abs(o)*.25-st*.15,a,X+st*ca,Y+st*sa,l,st))
    if not C: return None
    C.sort(reverse=True); q,a,X,Y,l,st=C[0]
    pts=[(X,Y)]; X,Y,a,l,c=T.refine(X,Y,a,l); pts=[(X,Y)]
    for hop in range(3):
        E=(X+l*np.cos(a),Y+l*np.sin(a)); pts.append(E)
        # a bend: a thin line goes on from here in another direction, and the straight way is blank
        t,mid,on,G=T.prof(E[0],E[1],a,16)
        if mid[3:].any(): break
        B=[]
        for b in np.radians(np.arange(0,360,3)):
            d=abs((b-a+np.pi)%(2*np.pi)-np.pi)
            if d<np.radians(12) or d>np.radians(125): continue
            XX,YY=E[0]+5*np.cos(b),E[1]+5*np.sin(b); l2,c2=T.run(XX,YY,b)
            if l2>=34 and c2>=12: B.append((c2,b,XX,YY,l2))
        if not B: break
        c2,b,XX,YY,l2=max(B); X,Y,a,l,c=T.refine(XX,YY,b,l2)
    return pts,a
def find(f):
    d=json.load(open(f)); s=d['frame']['scale']; ink=raster(d)
    labs=[(str(k),x/s,y/s) for k,x,y in d['labels']]
    dg,box=digits_of(ink,labs); T=L(ink&~dg); out=[]
    for (k,x,y),b in zip(labs,box):
        r=follow(T,k,x,y,b); out.append(dict(k=k,x=x,y=y,box=b,pts=None if r is None else [list(map(float,p)) for p in r[0]],a=None if r is None else float(r[1])))
    return d,ink,dg,out
if __name__ == '__main__':
    import glob, os, re
    src, work = sys.argv[1:3]
    pages = sys.argv[3:] or [re.search(r'(\d+)\.json', f)[1] for f in sorted(glob.glob(f'{src}/pdf-*.json'))]
    os.makedirs(work, exist_ok=True)
    for n in pages:
        d, ink, dg, out = find(f'{src}/pdf-{int(n):03d}.json')
        json.dump(out, open(f'{work}/l-{int(n):03d}.json', 'w'))
        print(n, d['slug'], len(out), 'no line:', [o['k'] for o in out if not o['pts']], flush=True)
