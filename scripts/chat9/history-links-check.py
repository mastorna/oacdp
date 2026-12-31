import json,re,os,sys,html
S='/home/claude/work/site-demo/parts/'
D={}
for f in sorted(os.listdir(S)):
    if f.endswith('.html'):
        m=re.search(r'<script[^>]*id="pp-data"[^>]*>(.*?)</script>',open(S+f).read(),re.S)
        if m: D[f[:-5]]=json.loads(m.group(1))
ids={k:{r['id'] for r in d['rows']} for k,d in D.items()}
bad=0;n=0;links=0
for k,d in D.items():
    for r in d['rows']:
        if r.get('hist'):
            n+=1
            h=d['hist'][r['hist']]
            if not any(s['id']==r['id'] for v in h['versions'] for s in v['s']): bad+=1; print('row not in own history',k,r['id'])
            for v in h['versions']:
                for s in v['s']:
                    links+=1
                    if s['id'] not in ids.get(s['slug'],()): bad+=1; print('dead',k,s['slug'],s['id'])
    H=d.get('history')
    if H:
        for p in H['positions'].values():
            for v in p['versions']:
                for s in v['sources']:
                    if s.get('href'):
                        a,b=s['href'].split('.html#row-'); links+=1
                        if b not in ids[a]: bad+=1; print('dead brake',k,s['href'])
print(n,'rows with history on pages;',links,'links;',bad,'bad')
for k in ['ill30','bt18','ill38','bt20','ill32','ill1','bt25']:
    print(k, os.path.getsize(S+k+'.html')//1024 if os.path.exists(S+k+'.html') else None,'KB', sum(1 for r in D.get(k,{'rows':[]})['rows'] if r.get('hist') or r.get('pos')),'of',len(D.get(k,{'rows':[]})['rows']))
tot=sum(os.path.getsize(S+f) for f in os.listdir(S) if f.endswith('.html')); print('all parts html',tot//1024,'KB')
for k in ['ill30','ill1','ill38','ill7','ill28']:
    d=D[k]; print(k,'hist rows',sum(1 for r in d['rows'] if r.get('hist')),'of',len(d['rows']),'hist KB',len(json.dumps(d.get('hist',{}),ensure_ascii=False))//1024,'data KB',len(json.dumps(d,ensure_ascii=False))//1024)
print('sum hist KB',sum(len(json.dumps(d.get('hist',{}),ensure_ascii=False)) for d in D.values())//1024)
