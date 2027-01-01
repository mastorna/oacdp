import json,re,sys
allr='-a' in sys.argv
for s in [x for x in sys.argv[1:] if x[0]!='-']:
    h=open(f'site-demo/parts/{s}.html').read(); d=json.loads(re.search(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',h,re.S)[1]); H=d.get('hist') or {}
    print('==',s)
    for r in d['rows']:
        pn=r['pn'] or ''
        if re.match(r'N ?\d|^$',pn) : continue
        a=re.sub(r'\s+',' ',str(r.get('a') or '')).replace('from Engine No.','>E').replace('up to Engine No.','<E').replace('from Chassis No.','>').replace('up to Chassis No.','<').replace('up to','<').replace('20 – ','20-')
        if not allr and not re.search('[<>]',a): continue
        print(f"{pn}|{re.sub(chr(10),' ',r['d'])[:62]}|{a[:70]}|{r.get('hist') or ''}")
