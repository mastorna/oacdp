import re,sys
T={'a':'25-, 30 bhp','b':'30-, 34-, 42-, 44 bhp','c':'42-, 44 bhp'}
def lim(s):
    m=re.match(r'^(c?)(?:>([^<]+))?(?:<(.+))?$',s)
    if not m or not (m[2] or m[3]): return s
    w='Chassis' if m[1] else 'Engine'
    if m[2] and m[3]: return f'from {w} No. {m[2].strip()} up to {m[3].strip()}'
    return f'from {w} No. {m[2].strip()}' if m[2] else f'up to {w} No. {m[3].strip()}'
Z='ZV/VJ 4 BR 8/1; ZV/VJR 4 BR 8/1; ZV/VJR 4 BR 25/1'; E='AL/EED 0.5/6 L 34; AL/EED 0.5/6 L 44; AL/EED 0.5/6 L 49'
V={'$V':'VE 4 BRS 383; '+Z,'$Z':Z,'$F':'AL/EED 0.4/6 L 4; '+E,'$E':E,'$D':'ZV/JU 4 R 3; 111 905 205 N; 131 905 205','$P':'ZV/PAU 4 R 5; ZV/PAU 4 R 6'}
out=[];last=''
for l in open(sys.argv[1]).read().split('\n'):
    for k,v in V.items(): l=l.replace(k,v)
    if l[:1] in '@#+~?' and (l[1:2]==' '): out.append(l); continue
    if not l.strip(): continue
    p=[x.strip() for x in l.split('|')]
    if p[2]=='=': p[2]=last
    last=p[2]
    if len(p)>4: p[4]=T.get(p[4],p[4])
    r=p[:5]+['']*(4-len(p))
    while len(r)>4 and not r[-1]: r.pop()
    out.append(' | '.join(r))
    if len(p)>5:
        for x in ([y for y in p[5].split('//') if y.strip()] if '//' in p[5] else p[5].split(';')): out.append('+ '+lim(x.strip()))
open(sys.argv[2],'w').write('\n'.join(out)+'\n')
