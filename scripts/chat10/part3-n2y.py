import sys,os,re,json
SEC={'h':'Rear Axle - Transmission','v':'Front Axle - Steering','m':'Engine, Clutch, and Heating System','k':'Fuel System','e':'Electrical System','a':'Body','r':'Frame','g':'General Modifications'}
DATE='the date, not the number, shows that this is a Type 2; see the note'
WHY={('R 11','304 950'):'a bus number of November 1957',('G 5','Feb. 56'):'the text says VW Seven seater bus',('A 18','Feb. 53'):'the heading says VW Ambulance',('A 30','1 July 56'):'the book says all types',('A 31','4 Sept. 56'):'the book says VW-Transporter',('A 56','1 Apr. 61'):'the text says seven and eight seater micro bus',('A 59','1 Sept. 61'):'the text says Delivery Van, Kombi and Pick-up',
 ('H 5','000 01'):'the heading says Transporter',('H 6','Type2'):'printed as Type2',('H 29','KD-93 938'):'the heading says Transporter',('H 35','Feb. 60'):'the text says all Transporters',('V 10','20-060'):'printed as 20-',
 ('M 28','187 674'):'printed below the Type 1 number',('K 7','187 674'):'printed below the Type 1 number',('M 34','KD-93 938'):'the text says VW Transporter',
 ('M 203','925 509'):'six digits, printed below the Type 1 number',('M 209','0 275 975'):'printed with (211500)',('M 210','1 274 424'):'printed above the Type 1 number',
 ('M 213','9 099 857'):'the text says Type 2',('K 9','223 700'):'printed below the Type 1 number',('K 9','2 190 925'):'printed as VW Transporter',('K 9','394 900'):'printed below the Type 1 number',
 ('K 10','469 506'):'six digits with a Type 2 engine number',('E 203','1 150 034'):'a Type 2 number of August 1963',('E 203','1 150 022'):'a Type 2 number of August 1963'}
def q(s): return json.dumps(s,ensure_ascii=False)
for f in sys.argv[2:]:
    book,sec=os.path.basename(f)[:-4].split('-'); scans={}; last=None
    for ln in open(f):
        if ln.startswith('#') or not ln.strip(): continue
        p=[x.strip() for x in ln.rstrip('\n').split(' | ')]
        assert len(p) in(7,8),(len(p),ln)
        pg,sc,date,ch,un,h,t=p[:7]; note=p[7] if len(p)>7 else None
        e=dict(page=pg,ditto=date=='=')
        if date=='=': date=last
        last=date
        e.update(date=date,chassis=[c.strip() for c in ch.split(';')] if ch not in('-','Type2') else [],units=[u.strip() for u in un.split(';')] if un!='-' else [],heading=h,text=t.split(' / '))
        for (a,b),w in WHY.items():
            if pg==a and (b in un or b==ch or b==date or ch.startswith(b)): e['type2']=w
        if note and note[0]=='@': e['same_as']=note[1:]
        elif note: e['note']=note
        scans.setdefault(sc,[]).append(e)
    for sc,es in scans.items():
        n=int(sc[1:]); base=200 if book=='progref6268' else 0
        if book=='progref4061' and sec=='e' and n>11: n-=1   # page E 22 was scanned twice (e011 and e012)
        pages=[f'{sec.upper()} {base+2*n-1}',f'{sec.upper()} {base+2*n}']
        o=[f'# Progressive Refinements {"1940-1961" if base==0 else "1962-1968"}, {SEC[sec]}, scan {book}/{sc}.jpg.',
           '# Only the Type 2 entries, read by Claude (AI) from the scan, as printed (spelling included). Not checked by a person.',
           '# ditto: the entry shares the date and numbers of the one above it. type2: why an entry without a usable chassis number counts.',
           '# same_as: VW printed the same change on that page too; the site shows that one.',
           f'book: {book}',f'scan: {sc}','only: Type 2','pages:']+[f'- {x}' for x in pages]+['entries:']
        for e in es:
            o.append(f"- page: {e['page']}"); 
            o.append(f"  date: {q(e['date'])}")
            if e['ditto']: o.append('  ditto: true')
            if e.get('type2'): o.append(f"  type2: {q(e['type2'])}")
            for k in('chassis','units'): o.append(f"  {k}: ["+', '.join(q(x) for x in e[k])+']')
            o.append(f"  heading: {q(e['heading'])}"); o.append('  text:'); o+= [f'  - {q(x)}' for x in e['text']]
            for k in('note','same_as'):
                if e.get(k): o.append(f'  {k}: {q(e[k])}')
        open(f'{sys.argv[1]}/{book}-{sc}.yml','w').write('\n'.join(o)+'\n')
