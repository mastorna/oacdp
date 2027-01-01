# edit hand.txt: edh.py < lines "PAGE - text" (remove line) / "PAGE + text" (add)
import sys,re
s=open('q63/hand.txt').read(); B=re.split(r'(?m)^(?=P \d+$)',s); D={int(b.split()[1]):b for b in B if b.startswith('P ')}; O=[int(b.split()[1]) for b in B if b.startswith('P ')]
for l in sys.stdin:
    l=l.strip()
    if not l: continue
    p,o,t=l.split(' ',2); p=int(p)
    if p not in D: D[p]=f'P {p}\n'; O.append(p)
    if o=='-':
        assert t+'\n' in D[p],l; D[p]=D[p].replace(t+'\n','',1)
    else: D[p]+=t+'\n'
open('q63/hand.txt','w').write(''.join(D[p] for p in O))
