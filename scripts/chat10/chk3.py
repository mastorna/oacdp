import json,http.server,threading,functools
from playwright.sync_api import sync_playwright
D='/home/claude/work/site-demo'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8899),functools.partial(H,directory=D)); threading.Thread(target=s.serve_forever,daemon=True).start()
B='http://127.0.0.1:8899/'
import re; g=open(D+'/assets/garage.js').read(); KEY=re.search(r'["\'](oacdp[^"\']*)["\']',g)[1]
IDX={}
import glob,os
for f in glob.glob(D+'/parts/*.html'):
    m=re.search(r'<script[^>]*id="pp-data"[^>]*>(.*?)</script>',open(f).read(),re.S)
    if m: IDX[os.path.basename(f)[:-5]]={r['pn'] for r in json.loads(m[1])['rows'] if r.get('hist')}
def SL(sl,pn):
    m=re.match(r'(ill\d+)([ab]\d.*)$',sl)
    if not m or sl in IDX: return sl
    n=m[1][3:]
    return next(x for x in (f'ill{n}',f'illa{n}',f'illb{n}',f'illc{n}') if pn in IDX.get(x,()))
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in (1280,390):
        cx=b.new_context(viewport={'width':w,'height':900}); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(B+'changes.html'); pg.screenshot(path=f'/home/claude/work/c-{w}.png')
        print(w,pg.inner_text('#ch-count'),'overflow',pg.evaluate('document.documentElement.scrollWidth-innerWidth'))
        pg.click('[data-sec=body]'); print(pg.inner_text('#ch-count')); pg.fill('#ch-q','tailgate door'.split()[1]); print(pg.inner_text('#ch-count')); pg.fill('#ch-q','zzz'); print(pg.is_visible('#ch-none'),pg.inner_text('#ch-count'))
        pg.goto(B+'your-bus.html'); pg.fill('#st-bname','Test'); pg.fill('#st-bchassis','1 096 270'); pg.click('#st-busform button'); pg.goto(B+'changes.html')
        print(pg.inner_text('#ch-bus'))
        for f in('on','after'): pg.click(f'[data-fit={f}]'); print(f,pg.inner_text('#ch-count'))
        pg.locator('.ch-year:not([hidden])').first.scroll_into_view_if_needed(); pg.screenshot(path=f'/home/claude/work/c-{w}-bus.png')
        a=pg.locator('.ch-src a[href*="parts/"]:visible').first; print(a.get_attribute('href')); a.click(); pg.wait_for_timeout(800); print(pg.url,pg.inner_text('#pp-part-pn'))
        # every told part shows its history with changes
        import yaml
        n=bad=0
        for c in yaml.safe_load(open('/home/claude/oacdp/data/parts/history/changes.yml')):
            sl,pn=c['rows'][-1][:2]; sl=SL(sl,pn); u=B+f'parts/{sl}.html'
            if not pg.url.startswith(u): pg.goto(u,wait_until='domcontentloaded'); pg.wait_for_timeout(250)
            i=pg.evaluate("pn=>JSON.parse(document.getElementById('pp-data').textContent).rows.findIndex(r=>r.pn===pn&&r.hist)",pn)
            pg.evaluate("i=>document.querySelector(`.pp-row[data-i=\"${i}\"]`).click()",i); pg.wait_for_timeout(60); n+=1
            t=pg.inner_text('#pp-hist') if pg.is_visible('#pp-hist') else ''
            if 'what changed' not in t.lower() or pg.evaluate('document.documentElement.scrollWidth-innerWidth')>0: bad+=1; print('BAD',sl,pn,i,t[:80])
        print('histories',n,'bad',bad,'errors',errs)
        for sl,pn in(('ill36','211 711 305 B'),('ill39a','211 829 105 Q'),('ill40','211 837 205 D'),('illc38','211 809 031 D'),('ill34','211 703 517 B')):
            pg.goto(B+f'parts/{sl}.html'); pg.wait_for_timeout(300); i=pg.evaluate("pn=>JSON.parse(document.getElementById('pp-data').textContent).rows.findIndex(r=>r.pn===pn&&r.hist)",pn)
            pg.evaluate("i=>document.querySelector(`.pp-row[data-i=\"${i}\"]`).click()",i); pg.wait_for_timeout(200); pg.locator('#pp-hist').screenshot(path=f'/home/claude/work/hh-{w}-{sl}.png')
        cx.close()
    b.close()
