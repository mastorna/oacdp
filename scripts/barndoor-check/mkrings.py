import yaml,cv2,numpy as np,sys
R='/home/claude/oacdp/data/parts/vw-5054/rings.yml'
def norm(n):
    g=cv2.imread(f'/tmp/bd/{n}.png',0); bg=cv2.resize(cv2.GaussianBlur(cv2.resize(g,None,fx=.25,fy=.25),(0,0),12),(g.shape[1],g.shape[0])); return cv2.divide(g,bg,scale=255)<150
P={};cur=None
def C(h,x,y): return (round((80 if h=='L' else 1130)+x/1.5),round(150+y/1.5)) if h!='A' else (x,y)
for l in open('/home/claude/work/rings5.txt'):
    f=l.split()
    if f[0]=='P': n=int(f[1]); H=f[2]; P.setdefault(n,{'labels':[],'ends':{}}); ink=norm(n); continue
    a,b=l.strip().split('|'); k,x,y=a.split(); x,y=C(H,int(x),int(y))
    # snap: glyph-sized ink blobs whose centre lies near the point
    w=len(k)*9+12; y0,x0=max(0,y-24),max(0,x-w-8); win=ink[y0:y+25,x0:x+w+9].astype('uint8')
    c,lab,st,ce=cv2.connectedComponentsWithStats(win,connectivity=8)
    B=[st[i] for i in range(1,c) if 12<=st[i][3]<=30 and 2<=st[i][2]<=44 and st[i][4]>=25 and abs(ce[i][0]+x0-x)<=w and abs(ce[i][1]+y0-y)<=12]
    if not B: print('no digits',n,k,x,y)
    else:
        X0=min(s[0] for s in B)+x0; X1=max(s[0]+s[2] for s in B)+x0; Y0=min(s[1] for s in B)+y0; Y1=max(s[1]+s[3] for s in B)+y0
        nx,ny=round((X0+X1)/2),round((Y0+Y1)/2)
        want=(16 if len(k)==1 else 27)
        if abs(nx-x)>7 or abs(ny-y)>7 or X1-X0>want*1.6 or Y1-Y0>32:
            pass
        else: x,y=nx,ny
    P[n]['labels'].append([k,x,y])
    for p in b.split(';'):
        q=p.split(); h=H
        if q[0] in 'LRA': h=q.pop(0)
        P[n]['ends'].setdefault(k,[]).append(list(C(h,int(q[0]),int(q[1]))))
head=''.join(l for l in open(R) if l.startswith('#')); d=yaml.safe_load(open(R))
EX=yaml.safe_load(open('/home/claude/work/extra5.yml')) or {}
for n,s in P.items():
    s['labels'].sort(key=lambda l:(int(l[0]),l[1])); s['ends']={k:s['ends'][k] for k in sorted(s['ends'],key=int)}
    d['pages'][n]={**EX.get(n,{}),**s}
with open(R,'w') as fh: fh.write(head); yaml.safe_dump(d,fh,default_flow_style=None,width=140)
# keys on the drawing against keys in the list
import glob,os
B='/home/claude/oacdp/data/parts/vw-5054/'; ill=yaml.safe_load(open(B+'pages.yml'))['illustrations']
for n,s in P.items():
    for i in ill:
        if n in i['drawing_pages']:
            K=set()
            for p in i['list_pages']:
                f=[q for q in (B+f'page-readings/b{p}.yml',B+f'wip/page-readings/b{p}.yml') if os.path.exists(q)]
                if not f: print('missing',p); continue
                K|={r['key'] for r in yaml.safe_load(open(f[0]))['rows'] if r.get('key','') not in ('','–')}
            D={l[0] for l in s['labels']}
            print(n,'Bildtafel',i['number'],len(s['labels']),'rings',len(D),'keys; ring without row',sorted(D-K,key=str),'row without ring',sorted(K-D,key=str))
