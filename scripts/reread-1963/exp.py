import re,sys
T={'y':'M 24','z':'M 208','q':'211-238, 261-274','r':'M 142, M 143, M 144','s':'221-244, 271-274','t':'M 113, M 132','u':'M 150/271','v':'225, 228, 235-244','w':'221-244','k':'211-244, 271-274','l':'211-244','m':'261-264','n':'271-274','o':'241, 244','p':'221-228, 241, 244','h':'Engine – 1.2 Liter','i':'Engine – 1.5 Liter','a':'25-, 30 bhp','b':'30-, 34-, 42-, 44 bhp','c':'42-, 44 bhp','d':'30-, 34 bhp','e':'34-, 42-, 44 bhp','f':'25-, 30-, 34 bhp','g':'25-, 30-, 34-, 42 bhp'}
def pn(s):
    m=re.match(r'^(\*?)(\d{3})(\d{3})(\d{3})([A-Z]{0,2})$',s)
    if m: return f'{m[1]}{m[2]} {m[3]} {m[4]} {m[5]}'.strip()
    m=re.match(r'^N(\d\d)(\d{3})(\d{1,2})$',s)
    return f'N {m[1]} {m[2]} {m[3]}' if m else s
def num(s):
    s=s.strip()
    if s in ('J','K','P','Q'): return {'J':'20 – 117 901','K':'20 – 117 902','P':'1 144 281','Q':'1 144 282'}[s]
    if s=='A': return '3 399 999'
    if s=='B': return '3 400 000'
    if re.fullmatch(r'\d{5,9}',s): return re.sub(r'(?<=\d)(?=(\d{3})+$)',' ',s)
    if re.fullmatch(r'20-\d{7}',s): return f'20 – {s[3]} {s[4:7]} {s[7:]}'
    if re.fullmatch(r'20-\d{6}',s): return f'20 – {s[3:6]} {s[6:]}'
    if re.fullmatch(r'H\d{7}',s): return f'H {s[1]} {s[2:5]} {s[5:]}'
    return s
def lim(s):
    if s=='C': return 'comprising:'
    if s=='X': return '(for engines with excessive oil consumption)'
    if s=='G1': return '(for Germany only)'
    if s=='U1': return '(for USA only)'
    if s=='M6': return 'M 620 and from Chassis No. 217 000 001'
    if s=='W': return 'M 216 and from Chassis No. 1 144 282'
    if s[:1]=='!': return 'M 216 and '+lim(s[1:])
    m=re.match(r'^(c?)(?:>([^<]+))?(?:<(.+))?$',s)
    if not m or not (m[2] or m[3]): return s
    w='Chassis' if m[1] else 'Engine'
    if m[2] and m[3]: return f'from {w} No. {num(m[2])} up to {num(m[3])}'
    return f'from {w} No. {num(m[2])}' if m[2] else f'up to {w} No. {num(m[3])}'
Z='ZV/VJ 4 BR 8/1; ZV/VJR 4 BR 8/1; ZV/VJR 4 BR 25/1'; E='AL/EED 0.5/6 L 34; AL/EED 0.5/6 L 44; AL/EED 0.5/6 L 49'
V={'$W':'LJ/REF 160/6/2500 L 13; LJ/REF 160/6/2500 L 17; LJ/REF 160/6/2500 L 21','$G':'LJ/REG 180/6/2500 L 2; LJ/REG 180/6/2500 L 3','$L':'LJ/GEG 200/6/2600 L 19','$R':'RED 130/6/2600 AL 16','$N':'211 903 021; 113 903 021 A/C; 111 903 021 J','$S':'211 911 021; 111 911 021 D; 113 911 021 A','$J':'ZV/JU 4 R 3; 111 905 205 N','$V':'VE 4 BRS 383; '+Z,'$Z':Z,'$F':'AL/EED 0.4/6 L 4; '+E,'$E':E,'$D':'ZV/JU 4 R 3; 111 905 205 N; 131 905 205','$P':'ZV/PAU 4 R 5; ZV/PAU 4 R 6'}
out=[];last=''
for l in open(sys.argv[1]).read().split('\n'):
    if l.startswith('%F '):
        k,d=l[3:].split('|')
        for i,(n,c) in enumerate(((1,'red'),(2,'black'),(3,'turquoise'),(4,'mouse grey'),(6,'velvet green'),(7,'cumulus white'),(8,'Titian'))):
            out.append(f"{k if i==0 else ''} | N 60 310 {n} | Plastic filler{d}, {c} | * | 241, 244".strip())
            if i==0: out.append('~ printed as colour lines under one name, with one quantity and type')
        continue
    for k,v in V.items(): l=l.replace(k,v)
    if l[:1]=='+' and l[1:2]==' ':
        q=[x.strip() for x in l[2:].split('|')]; q[0]=lim(q[0])
        if len(q)>2: q[2]=T.get(q[2],q[2])
        out.append('+ '+' | '.join(q)); continue
    if l[:1] in '@#~?' and (l[1:2]==' '): out.append(l); continue
    if not l.strip(): continue
    p=[x.strip() for x in l.split('|')]
    p[1]=pn(p[1]); p[2]=p[2].replace(' - ',' – ')
    if len(p)>3 and p[3]=='x': p[3]='×'
    if p[2]=='=': p[2]=last
    last=p[2]
    if len(p)>4 and re.fullmatch(r'[a-g][AB]',p[4]):
        w='<A' if p[4][1]=='A' else '>B'; p[4]=p[4][0]
        if len(p)>5: p[5]+=(w if '//' in p[5] else ';'+w)
        else: p.append(w)
    if len(p)>4: p[4]=T.get(p[4],p[4])
    r=p[:5]+['']*(4-len(p))
    while len(r)>4 and not r[-1]: r.pop()
    out.append(' | '.join(r))
    if len(p)>5:
        for x in ([y for y in p[5].split('//') if y.strip()] if '//' in p[5] else p[5].split(';')): out.append('+ '+lim(x.strip()))
open(sys.argv[2],'w').write('\n'.join(out)+'\n')
