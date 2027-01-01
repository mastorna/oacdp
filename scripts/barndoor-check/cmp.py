# distance between the old automatic ends and the new read ones, + shape changes
import json,sys
for n in map(int,sys.argv[1:]):
    a=json.load(open(f'bd-before/pdf-{n:03d}.json')); b=json.load(open(f'bd-drawings/pdf-{n:03d}.json'))
    s=b['frame']['scale'];o=b['frame']['crop'][:2]; out=[]
    for k,e in b['ends'].items():
        ao=a['ends'].get(k,[])
        for x,y in e:
            m=min((((x-u)**2+(y-v)**2)**.5/s for u,v in ao),default=999)
            if m>22: out.append(f"{k}({round(x/s+o[0])},{round(y/s+o[1])} was {[(round(u/s+o[0]),round(v/s+o[1])) for u,v in ao]})")
    print(f"## {n} same frame {a['frame']==b['frame']} shapes {len(a['parts'])}->{len(b['parts'])}; no shape now: {[k for k in b['ends'] if k not in b['parts']]}; changed shape {sum(a['parts'].get(k)!=b['parts'].get(k) for k in b['ends'])}\n  far:",'; '.join(out))
