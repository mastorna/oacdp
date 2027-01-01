import yaml,re
R='/home/claude/oacdp/data/'; dg=lambda s:re.sub(r'\D','',str(s)); by={}
for f in('body','frame','general'):
    for e in yaml.safe_load(open(f'{R}refinements/type2-{f}.yml'))['entries']: by.setdefault(e['page'],[]).append(e)
cs=yaml.safe_load(open(R+'parts/history/changes.yml').read().split('# === body, frame and general')[1].split('\n',1)[1])
by2={}
for c in cs:
    for pn,v in c['versions'].items():
        for x in v['changes']:
            at=x if x.get('chassis') else v['since']
            k=(x['page'],at['chassis'],at['date']); by2.setdefault(k,{}).setdefault(f"{x['what']}: {x['now']} | was {x.get('was')}",[]).append(c['part']+' '+pn)
for (p,ch,d),xs in sorted(by2.items(),key=lambda q:(q[0][0][0],int(q[0][0].split()[1]))):
    hits=[e for e in by[p] if any(dg(ch)==dg(re.sub(r'\(.*?\)|\[.*?\]','',n.get('chassis') or '')) for n in e['type2'])]
    print(f'\n## {p} {d} {ch}')
    for e in hits: print('   =',e['heading'],'//',' / '.join(e['text'])[:330])
    for t,ps in xs.items(): print('   *',t,' <<',', '.join(ps[:3])[:150],f'(+{len(ps)-3})' if len(ps)>3 else '')
