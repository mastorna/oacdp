import json,subprocess,base64,hashlib,os,sys,time
from concurrent.futures import ThreadPoolExecutor
ID,OUT=sys.argv[1:3]
files={}
def walk(n,p):
    for x in n:
        q=p+[x['name']]
        if x['type']=='directory': walk(x.get('children',[]),q)
        elif x['type']=='file': files['/'.join(q)]=x['uid']
walk(json.load(open('/home/claude/work/live-tree.json')),[])
json.dump(files,open('/home/claude/work/live-files.json','w'))
def get(it):
    p,u=it; d=os.path.join(OUT,p)
    if os.path.exists(d) and hashlib.sha1(open(d,'rb').read()).hexdigest()==u: return
    for k in range(4):
        r=subprocess.run(['vercel','api',f'/v8/deployments/{ID}/files/{u}'],capture_output=True,text=True,cwd='/home/claude/vercel/oacdp-barndoor-demo')
        try:
            b=base64.b64decode(json.loads(r.stdout)['data'])
            assert hashlib.sha1(b).hexdigest()==u
            os.makedirs(os.path.dirname(d),exist_ok=True); open(d,'wb').write(b); return
        except Exception as e: err=(r.stdout+r.stderr)[:200]; time.sleep(3*(k+1))
    print('FAILED',p,err,flush=True)
import re
files={p:u for p,u in files.items() if re.match(r'src/(parts/scans/bd-|assets/|parts/assets/era|robots|vercel.json|.vercelignore|parts/book-pages.json)',p)}
print(len(files),'files',flush=True)
with ThreadPoolExecutor(14) as ex:
    for i,_ in enumerate(ex.map(get,sorted(files.items())),1):
        if i%200==0: print(i,time.strftime('%X'),flush=True)
print('done',flush=True)
