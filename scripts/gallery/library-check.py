import threading,http.server,functools,yaml
from playwright.sync_api import sync_playwright
L=yaml.safe_load(open('/home/claude/oacdp/src/_data/library.yml'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/work/site-demo')); threading.Thread(target=srv.serve_forever,daemon=True).start()
bad=n=0
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w in (1280,390):
        p=b.new_page(viewport={'width':w,'height':844}); p.on('pageerror',lambda e:print('ERR',e))
        p.goto(f'http://127.0.0.1:{srv.server_port}/library.html')
        for v in p.eval_on_selector_all('#st-fv button','b=>b.map(x=>x.dataset.v)'):
            p.click(f'#st-fv [data-v="{v}"]')
            for k in p.eval_on_selector_all('#st-fk button','b=>b.map(x=>x.dataset.k)'):
                p.click(f'#st-fk [data-k="{k}"]')
                got=p.eval_on_selector_all('.st-doc','d=>d.filter(x=>x.offsetParent).map(x=>x.querySelector(".st-doc-t").textContent)')
                want=[d['title'] for d in L if (not v or v in d['vehicles'] or 'all' in d['vehicles']) and (not k or d['kind']==k)]
                n+=1
                if got!=want or p.is_visible('#st-libnone')!=(not want): bad+=1; print('BAD',w,v,k,len(got),len(want))
                if w==390 and v=='type4' and k=='parts': p.screenshot(path='/home/claude/work/lib-none.png')
print(n,'pairs,',bad,'wrong')
