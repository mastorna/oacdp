import json,re,sys
for s in sys.argv[1:]:
    h=open(f'site-demo/parts/{s}.html').read(); d=json.loads(re.search(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',h,re.S)[1]); H=d.get('hist') or {}
    print('==',s)
    for r in d['rows']:
        pn=r['pn'] or ''
        if re.match(r'N ?\d|^$',pn) : continue
        a=re.sub(r'\s+',' ',str(r.get('a') or '')).replace('from Engine No.','>E').replace('up to Engine No.','<E').replace('from Chassis No.','>C').replace('up to Chassis No.','<C').replace('up to','<').replace('20 – ','20-')
        print(f"{pn} | {re.sub(chr(10),' ',r['d'])[:70]} | {a[:120]} | {r.get('hist') or ''}")
