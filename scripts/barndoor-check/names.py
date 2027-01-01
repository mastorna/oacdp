import yaml,sys,glob
B='/home/claude/oacdp/data/parts/vw-5054/'; ill=yaml.safe_load(open(B+'pages.yml'))['illustrations']
for n in map(int,sys.argv[1:]):
    i=next(i for i in ill if n in i['drawing_pages']); d=yaml.safe_load(open(B+f"catalog/{i['slug']}.yml"))
    o={}
    for r in d['rows']:
        k=str(r.get('key') or '')
        if k not in ('','–'): o.setdefault(k,str(r.get('description') or r.get('desc') or r.get('d')).split('\n')[0][:44])
    print('##',n,i['number'],' | '.join(f'{k} {v}' for k,v in o.items()))
