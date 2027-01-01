import yaml,re,glob,sys
R='/home/claude/oacdp/data/'
L=getattr(yaml,'CSafeLoader',yaml.SafeLoader)
dg=lambda s:re.sub(r'\D','',str(s))
by={}
for f in ('engine','fuel','electrical'):
    d=yaml.load(open(f'{R}refinements/type2-{f}.yml'),L); es=d['entries'] if isinstance(d,dict) else d
    for e in es: by.setdefault(e['page'],[]).append(e)
if len(sys.argv)<2: print(es[0]); sys.exit()
M='# === engine, fuel system and electrical'
cs=yaml.load(open(R+'parts/history/changes.yml').read().split(M)[1].split('\n',1)[1],L)
a,b=map(int,sys.argv[1:3]); last=None
for c in cs[a:b]:
    print('\n##',c['part'])
    for pn,v in c['versions'].items():
        print(' ',pn,'| since',v.get('since'),'| N:',v.get('note'),'| CHK:',v.get('check'))
        for x in v['changes']:
            at=x if x.get('chassis') else v['since']
            hits=[e for e in by[x['page']] if dg(at['chassis']) in re.sub(r'(?<=\d)[ \-–](?=\d)','',str(e))]
            print('   *',x['what'],':',x['now'],'| was',x.get('was'),'|',x['page'],at['date'],at['chassis'])
            k=(x['page'],at['chassis'])
            if k!=last:
                for e in hits: print('       =',re.sub(r'\s+',' ',' '.join(str(e.get(q) or '') for q in('title','what','text','old','new','was','now','note','applies'))))
            last=k
