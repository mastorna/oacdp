import sys,os,re,json
SEC={'h':('Rear Axle - Transmission'),'v':('Front Axle - Steering')}
WHY={('H 5','000 01'):'the heading says Transporter',('H 6','Type2'):'printed as Type2',('H 29','KD-93 938'):'the heading says Transporter',('H 35','Feb. 60'):'the text says all Transporters',('V 10','20-060'):'printed as 20-'}
def q(s): return json.dumps(s,ensure_ascii=False)
for f in sys.argv[2:]:
    book,sec=os.path.basename(f)[:-4].split('-'); scans={}; last=None
    for ln in open(f):
        if ln.startswith('#') or not ln.strip(): continue
        p=[x.strip() for x in ln.rstrip('\n').split(' | ')]
        assert len(p)==7,(len(p),ln)
        pg,sc,date,ch,un,h,t=p
        e=dict(page=pg,ditto=date=='=')
        if date=='=': date=last
        last=date
        e.update(date=date,chassis=[c.strip() for c in ch.split(';')] if ch not in('-','Type2') else [],units=[u.strip() for u in un.split(';')] if un!='-' else [],heading=h,text=t.split(' / '))
        for (a,b),w in WHY.items():
            if pg==a and (b in un or b==ch or b==date or ch.startswith(b)): e['type2']=w
        scans.setdefault(sc,[]).append(e)
    for sc,es in scans.items():
        n=int(sc[1:]); base=200 if book=='progref6268' else 0
        pages=[f'{sec.upper()} {base+2*n-1}',f'{sec.upper()} {base+2*n}']
        o=[f'# Progressive Refinements {"1940-1961" if base==0 else "1962-1968"}, {SEC[sec]}, scan {book}/{sc}.jpg.',
           '# Only the Type 2 entries, read by Claude (AI) from the scan, as printed (spelling included). Not checked by a person.',
           '# ditto: the entry shares the date and numbers of the one above it. type2: why an entry without a full chassis number counts.',
           f'book: {book}',f'scan: {sc}','only: Type 2','pages:']+[f'- {x}' for x in pages]+['entries:']
        for e in es:
            o.append(f"- page: {e['page']}"); 
            o.append(f"  date: {q(e['date'])}")
            if e['ditto']: o.append('  ditto: true')
            if e.get('type2'): o.append(f"  type2: {q(e['type2'])}")
            for k in('chassis','units'): o.append(f"  {k}: ["+', '.join(q(x) for x in e[k])+']')
            o.append(f"  heading: {q(e['heading'])}"); o.append('  text:'); o+= [f'  - {q(x)}' for x in e['text']]
        open(f'{sys.argv[1]}/{book}-{sc}.yml','w').write('\n'.join(o)+'\n')
