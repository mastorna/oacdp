import json
d=json.load(open('/home/claude/work/drawings/pdf-341.json'))
X0,Y0=d['frame']['crop'][:2]
h=json.load(open('/home/claude/oacdp/src/_data/parts/vw-tpl-1963-08/ill32-drawing.json'))
H=[(str(k),x*2+260,y*2+330) for k,x,y in h['labels']]
M=[(k,x*2+X0,y*2+Y0) for k,x,y in d['labels']]
ok=[m for m in M if any(hk==m[0] and abs(hx-m[1])<40 and abs(hy-m[2])<40 for hk,hx,hy in H)]
print('ill32 labels',len(M),'right',len(ok),'of hand',len(H),'wrong',len(M)-len(ok))
