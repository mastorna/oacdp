import json,hashlib,os
F=json.load(open('/home/claude/work/live-files.json')); F={k[4:]:v for k,v in F.items() if k.startswith('src/')}
R='/home/claude/work/site-demo/'; N={}
for d,_,fs in os.walk(R):
    for f in fs: p=os.path.join(d,f); N[p[len(R):]]=hashlib.sha1(open(p,'rb').read()).hexdigest()
ch=[k for k in F if k in N and F[k]!=N[k]]
print('live',len(F),'new',len(N),'changed',len(ch),sorted(ch)[:60]); print('gone',[k for k in F if k not in N][:40])
a=[k for k in N if k not in F]; print('added',len(a),sorted({k.split('/')[0] for k in a}))
