import re,json,glob,collections,html
R=[]
for f in sorted(glob.glob('/home/claude/work/site-demo/parts/*.html')):
    m=re.search(r'id="pp-data"[^>]*>(.*?)</script>',open(f).read(),re.S)
    if not m: continue
    d=json.loads(m[1]); p=f.split('/')[-1]
    for r in d.get('rows',[]): r['_p']=p; r['_era']=d.get('era'); R.append(r)
json.dump(R,open('/home/claude/work/rows.json','w'))
L=[r for r in R if not r.get('types')]
print(len(R),len(L)); print(L[5])
mask=lambda s:re.sub(r'\d{1,3}( \d{3})+|\d{6,}|20 ?[–-] ?\d{3} ?\d{3}','#',s or '')
tm=collections.Counter(mask(r.get('tm')) for r in L)
print('TM',len(tm)); 
for k,v in tm.most_common(): print(v,repr(k))
