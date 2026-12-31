import sys,json,random
from playwright.sync_api import sync_playwright
import http.server,threading,functools
D='/home/claude/work/site-demo'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8899),functools.partial(H,directory=D)); threading.Thread(target=s.serve_forever,daemon=True).start()
B='http://127.0.0.1:8899/'
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in (1280,390):
        cx=b.new_context(viewport={'width':w,'height':900}); pg=cx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        def pick(u,pn):
            pg.goto(B+u,wait_until='domcontentloaded'); pg.wait_for_timeout(500)
            i=pg.evaluate("pn=>JSON.parse(document.getElementById('pp-data').textContent).rows.findIndex(r=>r.pn===pn)",pn)
            pg.locator(f'.pp-row[data-i="{i}"]').click(); pg.wait_for_timeout(300)
        for u,pn,shot in [('parts/bt18.html','211 501 341','bt18'),('parts/ill30.html','211 501 615 A','ill30'),('parts/ill5.html','113 119 163','ill5'),('parts/bt20.html','211 601 021','bt20'),('parts/ill32.html','211 601 023 A','ill32'),('parts/bt23.html','715 129','bt23')]:
            pick(u,pn)
            print(w,u,'| hist shown:',pg.is_visible('#pp-hist'),'| overflow',pg.evaluate('document.documentElement.scrollWidth-innerWidth'),'errs',errs)
            if w==1280: print(pg.inner_text('#pp-hist')[:900],'\n')
            pg.locator('#pp-hist').screenshot(path=f'/home/claude/work/h-{w}-{shot}.png')
        # chassis: 1960 bus
        pick('parts/ill30.html','211 501 615 A'); pg.fill('#pp-chassis','614 455'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
        print('CHASSIS',pg.inner_text('#pp-hist')[:500])
        # follow the cross-book link
        pick('parts/bt18.html','211 501 341'); pg.locator('#pp-hist a.pp-var-pn').first.click(); pg.wait_for_timeout(900)
        print('FOLLOW',pg.url,'|',pg.inner_text('#pp-part-pn'))
        # source button opens this book's page
        pick('parts/bt18.html','211 501 341'); pg.locator('#pp-hist button.pp-hist-src').first.click(); pg.wait_for_timeout(300)
        print('SOURCE',pg.inner_text('#pp-lightbox-t'))
        for u in ('index.html','how-built.html'):
            pg.goto(B+u); pg.wait_for_timeout(300); pg.screenshot(path=f'/home/claude/work/h-{w}-{u[:-5]}.png',full_page=True); print(w,u,'overflow',pg.evaluate('document.documentElement.scrollWidth-innerWidth'))
        print('errors',errs); cx.close()
    b.close()
