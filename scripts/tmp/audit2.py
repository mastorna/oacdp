import re,glob,os,json,sys
site=sys.argv[1] if len(sys.argv)>1 else '/home/claude/work/site2/parts'
tot=nr=0; res=[]
for f in sorted(glob.glob(site+'/ill*.html')):
    t=open(f).read()
    rings=re.findall(r'<circle class="pp-dring( pp-dring-norow)?" data-key="([^"]+)"',t)
    if not rings: continue
    keys={}
    for no,k in rings: keys[k]= keys.get(k,True) and bool(no)
    n=len(keys); m=sorted([k for k,v in keys.items() if v], key=lambda k:(re.sub(r'[\d ]','',k), int(re.sub(r'\D','',k) or 0)))
    tot+=n; nr+=len(m); res.append((os.path.basename(f)[:-5],n,len(m),m))
for r in res: print(f"{r[0]:12} rings {r[1]:4} no row {r[2]:4}  {' '.join(r[3])[:150]}")
print(f"TOTAL distinct ring keys {tot}, without a row {nr}, covered {100*(tot-nr)/tot:.1f}%")
json.dump(res,open('/tmp/audit-before.json','w'))
