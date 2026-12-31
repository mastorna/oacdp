import sys,re,json,os
C=["21:1","21:3","21:4","21:5","21:6","22:1","22:3","22:4","22:5","22:8","23:1","23:3","23:4","23:5","23:7","23:8","24:1","24:4","26:1","26:3","26:4","27:1","27:3","27:4"]
q=lambda s:json.dumps(s,ensure_ascii=False)
out=sys.argv[2]; pages={}; cur=None
for ln,l in enumerate(open(sys.argv[1]),1):
    l=l.rstrip('\n')
    if not l.strip(): continue
    if l[0]=='@':
        n,b=l[1:].split(); cur=pages[n]=[f'page: {n}',f'bildtafel: "{b}"','grid_columns: ['+','.join(map(q,C))+']','rows:']; continue
    if l[0]=='#': cur.append('  - heading: '+q(l[1:].strip())); continue
    f=[x.strip() for x in l.split('|')]; f+=['']*(10-len(f))
    k,pn,de,en,fr,qt,uns,more,rem,note=f[:10]
    if note=='AR': note="grid prints 'nach Bedarf · as required · selon besoin' across all columns; qty cells left empty"
    Q=[]
    qt=re.sub(r'\bS(\d+)',r'-x8 \1x2 -x3 \1x5 -x6',qt)
    qt=re.sub(r'\bL(\d+)',lambda m:' '.join(c if c=='-' else m[1] for c in 'a a - a - a a - a - a a - a a - a - a a - a a -'.split()),qt)
    qt=re.sub(r'\bR(\d+)',lambda m:' '.join(c if c=='-' else m[1] for c in '- - a - a - - a - a - - a - - a - a - - a - - a'.split()),qt)
    for t in qt.split():
        m=re.fullmatch(r'(.+?)(?:x(\d+))?',t); Q+=[('–' if m[1]=='-' else '' if m[1]=='_' else m[1])]*int(m[2] or 1)
    assert len(Q)==24,(ln,l,len(Q))
    k='–' if k=='-' else k
    fix=lambda s:re.sub(r' - ',' – ',s)
    cur+=['  - key: '+q(k),'    part_no: '+q(pn),'    german: '+q(fix(de)),'    english: '+q(fix(en)),'    french: '+q(fix(fr)),'    more: '+json.dumps([m for m in more.split('~') if m],ensure_ascii=False),'    qty: ['+','.join(map(q,Q))+']','    remarks: '+q(rem),'    unsure: '+q(uns)]+(['    note: '+q(note)] if note else [])
for n,c in pages.items():
    open(f'{out}/b{n}.yml','w').write('\n'.join(c)+'\n'); print(n,sum(1 for x in c if x.startswith('  - key')),end='; ')
print()
