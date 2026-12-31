import json,re,sys,subprocess,base64,hashlib,os
F=json.load(open('/home/claude/work/live-files.json')); ID=open('/home/claude/work/live-id').read().strip()
from concurrent.futures import ThreadPoolExecutor
O='/home/claude/work/live-pages'; os.makedirs(O,exist_ok=True)
ks=[k for k in F if re.match(r'src/parts/(ill|bt)\w+\.html$',k)]
def g(k):
    d=O+'/'+k.split('/')[-1]
    if os.path.exists(d): return
    r=subprocess.run(['vercel','api',f'/v8/deployments/{ID}/files/{F[k]}'],capture_output=True,text=True,cwd='/home/claude/vercel/oacdp-barndoor-demo'); open(d,'wb').write(base64.b64decode(json.loads(r.stdout)['data']))
with ThreadPoolExecutor(10) as e: list(e.map(g,ks))
def H(f):
    m=re.search(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',open(f).read(),re.S)
    if not m: return {}
    d=json.loads(m[1]); h=d.get('hist') or {}
    return {r['id']:(r.get('pn'),[v['pn'] for v in h[r['hist']]['versions']] if r.get('hist') else None) for r in d['rows']}
for k in sorted(ks):
    s=k.split('/')[-1]; a=H(O+'/'+s); b=H('/home/claude/work/site-demo/parts/'+s)
    if a.keys()!=b.keys(): print('ROWS',s)
    for i in a:
        if a[i][1] and a[i][1]!=b[i][1] and not(b[i][1] and set(a[i][1])<=set(b[i][1])): print(s,i,a[i],'->',b[i][1])
