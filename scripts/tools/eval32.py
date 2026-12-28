import json
d=json.load(open('/home/claude/work/drawings/pdf-341.json')); h=json.load(open('/home/claude/oacdp/src/_data/parts/vw-tpl-1963-08/ill32-drawing.json'))
X0,Y0=d['frame']['crop'][:2]
tob=lambda b:[b[0]*2+X0,b[1]*2+Y0,b[2]*2+X0,b[3]*2+Y0]
hb={k:[b[0]*2+260,b[1]*2+330,b[2]*2+260,b[3]*2+330] for k,b in h['boxes'].items()}
def iou(a,b):
    ix=max(0,min(a[2],b[2])-max(a[0],b[0])); iy=max(0,min(a[3],b[3])-max(a[1],b[1])); i=ix*iy
    return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i)
res={k:(round(iou(tob(b),hb[k]),2) if k in hb else 'not in hand') for k,b in d['boxes'].items()}
print('auto shapes',len(d['boxes']),'hand',len(hb),res)
