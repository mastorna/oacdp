import json,re,os,glob
def H(f):
    m=re.search(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',open(f).read(),re.S)
    if not m: return {}
    d=json.loads(m[1]); h=d.get('hist') or {}
    return {r['id']:(r.get('pn'),[v['pn'] for v in h[r['hist']]['versions']] if r.get('hist') else None) for r in d['rows']}
for k in sorted(glob.glob('/home/claude/work/site-before/parts/*.html')):
    s=k.split('/')[-1]; a=H(k); b=H('/home/claude/work/site-demo/parts/'+s)
    if a.keys()!=b.keys(): print('ROWS',s)
    for i in a:
        if a[i][1] and a[i][1]!=b[i][1] and not(b[i][1] and set(a[i][1])<=set(b[i][1])): print(s,i,a[i],'->',b[i][1])
