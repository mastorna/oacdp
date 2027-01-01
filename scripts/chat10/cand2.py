# Candidates: a parts line whose printed "from" limit (engine or chassis) is the number of a change VW recorded
import json,re,glob,yaml,sys
P={}
for f in sorted(glob.glob('site-demo/parts/ill*.html')+glob.glob('site-demo/parts/bt*.html')):
    h=open(f).read(); m=re.search(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',h,re.S)
    if m: P[re.sub(r'.*/|\.html','',f)]=json.loads(m[1])['rows']
E=[]
for s in('engine','fuel','electrical'):
    for e in yaml.safe_load(open(f'/home/claude/oacdp/data/refinements/type2-{s}.yml'))['entries']:
        if e.get('same_as'): continue
        ns={re.sub(r'\D','',re.sub(r'\(.*?\)','',c.get('chassis') or '')) for c in e['type2']}|{re.sub(r'\D','',u) for u in e.get('units') or []}
        E.append((e,{n.lstrip('0') for n in ns if n}))
def nums(a): return [(k,re.sub(r'\D','',n).lstrip('0')) for k,n in re.findall(r'(from|up to)[^0-9]{0,40}?((?:20-|[HFKTDL][O0] ?)?\d[\d ]{5,11}\d)',a)]
skip=re.compile('ill(1a1|18a|5a5|7a7|56a56|33a|38a|43a|47a)')
byE={}
for s,rs in P.items():
    if skip.match(s): continue
    for r in rs:
        a=re.sub(r'\s+',' ',str(r.get('a') or ''))
        for k,n in nums(a):
            for i,(e,ns) in enumerate(E):
                for x in ns:
                    if n==x or (len(n)==len(x) and abs(int(n)-int(x))<=(1 if k=='up to' else 30)): byE.setdefault(i,[]).append((s,r['key'],r['pn'],r['d'].replace('\n',' ')[:60],a[:90],r.get('hist')))
SYN={'muffler':'silencer exhaust','dipstick':'oil','fan':'belt pulley','belt':'belt','heater':'heat','heating':'heat','junction':'heat','valve':'valve','generator':'regulator','light':'lamp tail stop','lights':'lamp','headlamps':'headlamp','headlights':'headlamp','cleaner':'filter','crankcase':'crankcase','tap':'tap','indicator':'indicator flash','indicators':'indicator flash','relay':'flasher','wiper':'wiper','starter':'start','coil':'coil'}
STOP=set('with from for and the left right upper lower front rear now type system mm dia'.split())
def stems(t):
    w=[x for x in re.findall(r'[a-z]{3,}',t.lower()) if x not in STOP]; w+=[y for x in w for y in SYN.get(x,'').split()]
    return {x[:5] for x in w}
for i in sorted(byE):
    e=E[i][0]; print('##',e['page'],'|',e['heading'],'|',' / '.join(e['text'])[:110],'|',*[c.get('chassis') for c in e['type2']],e.get('units'))
    for x in sorted(x for x in set((a,c,d,f,g) for a,b,c,d,f,g in byE[i]) if stems(E[i][0]['heading'])&stems(x[2]) and not (x[1] or '').startswith('N ')) if 0 else sorted([x for x in set((a,c,d,f,g) for a,b,c,d,f,g in byE[i]) if stems(E[i][0]['heading'])&stems(x[2]) and not (x[1] or '').startswith('N ')],key=str)[:14]: print('   ',*x,sep=' | ')
