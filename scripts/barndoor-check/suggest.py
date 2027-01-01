# propose `shapes` points for keys that got no shape (or only a speck): small outlines round the leader's end
import sys,json,glob,cv2,numpy as np,yaml
from scipy import ndimage
R=yaml.safe_load(open('/home/claude/oacdp/data/parts/vw-5054/rings.yml'))['pages']
def comps(n):
    sp=R[n]; b=sp.get('enlarge',1)
    g=cv2.imread(glob.glob(f'bd-pages/{n:03d}.*')[0],0)
    if b>1: g=cv2.resize(g,None,fx=b,fy=b,interpolation=cv2.INTER_CUBIC)
    bg=cv2.resize(cv2.GaussianBlur(cv2.resize(g,None,fx=.25,fy=.25),(0,0),12),(g.shape[1],g.shape[0]))
    ink=cv2.divide(g,bg,scale=255)<sp.get('dark',150)
    lab,k=ndimage.label(ink,structure=np.ones((3,3))); sz=np.bincount(lab.ravel()); ob=ndimage.find_objects(lab)
    return sp,b,lab,sz,ob
if __name__=='__main__':
  for n in map(int,sys.argv[1:]):
    sp,b,lab,sz,ob=comps(n); d=json.load(open(f'bd-drawings/pdf-{n:03d}.json'))
    res={}
    lb=[(x*b,y*b) for _,x,y in sp['labels']]
    allends=[(k,x*b,y*b) for k,p in sp['ends'].items() for x,y in p]
    for k,pts in sp['ends'].items():
        box=d['boxes'].get(k); 
        if k in d['parts'] : continue
        for x,y in pts:
            x*=b;y*=b; c=[]
            y0,x0=max(0,y-30),max(0,x-30)
            for i in np.unique(lab[y0:y+31,x0:x+31]):
                if not i or sz[i]<40: continue
                s=ob[i-1]; H=s[0].stop-s[0].start; W=s[1].stop-s[1].start
                if max(H,W)>110 : continue
                in_=s[1].start-5<=x<=s[1].stop+5 and s[0].start-5<=y<=s[0].stop+5
                cx,cy=(s[1].start+s[1].stop)/2,(s[0].start+s[0].stop)/2
                if not in_ or sz[i]/np.hypot(H,W)<1.5: continue
                if any(abs(cx-u)<20 and abs(cy-v)<14 for u,v in lb): continue
                if any(q!=k and np.hypot(u-cx,v-cy)<np.hypot(x-cx,y-cy) for q,u,v in allends): continue
                m=lab==i; w=cv2.boxFilter(m[max(0,s[0].start-16):s[0].stop+16,max(0,s[1].start-16):s[1].stop+16].astype('float32'),-1,(31,31),normalize=False)
                p=np.unravel_index(w.argmax(),w.shape); c.append([int((p[1]+max(0,s[1].start-16))/b),int((p[0]+max(0,s[0].start-16))/b)])
            if c: res.setdefault(k,[]).extend(c)
    print(n,'@ shapes:',json.dumps(res)); print('  none for',[k for k in sp['ends'] if k not in d['parts'] and k not in res])
