import sys
from playwright.sync_api import sync_playwright
import http.server,threading,functools,os
D='/home/claude/work/site-demo'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8899),functools.partial(H,directory=D)); threading.Thread(target=s.serve_forever,daemon=True).start()
B='http://127.0.0.1:8899/'
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in (1280,390):
        pg=b.new_page(viewport={'width':w,'height':900}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        for u in ['index.html','suppliers.html','how-built.html','library.html','your-bus.html','parts/bt1.html','parts/unmatched-1.html']:
            pg.goto(B+u,wait_until='load'); pg.wait_for_timeout(200)
            ov=pg.evaluate('document.documentElement.scrollWidth-innerWidth')
            if u.startswith('parts/'):
                ids=pg.evaluate("JSON.parse(document.getElementById('pp-data').textContent).rows.map((r,i)=>[r.conf,i])")
                k=[i for c,i in ids if c=='check']; i=(k or [0])[0]
                pg.locator(f'.pp-row[data-i="{i}"]').click(); pg.wait_for_timeout(300)
                print(w,u,'check rows',len(k),'|',pg.inner_text('#pp-part-conf'),'|',pg.inner_text('#pp-part-badges'))
                n=[i for c,i in ids if c!='check'][0]; pg.locator(f'.pp-row[data-i="{n}"]').click(); pg.wait_for_timeout(200)
                print('   settled:',pg.inner_text('#pp-part-conf'),'|',pg.inner_text('#pp-part-badges'),'| buy ->',pg.evaluate("document.querySelector('.pp-buy a').href"))
            print(w,u,'overflow',ov,'errors',errs)
            if u in('index.html','suppliers.html','how-built.html'): pg.screenshot(path=f'/home/claude/work/s-{w}-{u[:-5]}.png',full_page=True)
            if u=='parts/bt25.html': pg.locator('#pp-part').screenshot(path=f'/home/claude/work/s-{w}-part.png')
    b.close()
