import sys,re,threading,http.server,functools
from playwright.sync_api import sync_playwright
S=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=S)); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}/index.html'
import glob; N=len(glob.glob(S+'/assets/hero/*'))
cur=lambda p:p.evaluate("[...document.querySelectorAll('.st-hero-frame img')].filter(i=>!i.classList.contains('is-out')).map(i=>i.src.split('/').pop())")
def ok(n,c,x=''): print('OK  ' if c else 'FAIL',n,x)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,h in((1280,900),(390,844)):
        c=b.new_context(viewport={'width':w,'height':h}); p=c.new_page(); err=[]; p.on('pageerror',lambda e:err.append(str(e)))
        req=[]; p.on('request',lambda r:req.append(r.url) if '/hero/' in r.url else None)
        seen=[]
        for k in range(2*N):
            req.clear(); p.goto(U); p.wait_for_load_state('networkidle'); s=cur(p); seen.append(s[0]); 
            if len(req)!=1 or len(s)!=1: ok('one picture loaded',False,req)
        ok(f'{w}: every visit differs, all shown',all(a!=z for a,z in zip(seen,seen[1:])) and len(set(seen[:N]))==N,seen[:N])
        ok('no sideways scroll',p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        for k in range(N):
            p.evaluate('scrollTo(0,document.querySelector(".st-hero-pic").offsetTop-90)' if w<500 else 'scrollTo(0,0)'); p.wait_for_timeout(200)
            p.screenshot(path=f'/home/claude/work/g{w}-{cur(p)[0][:-5]}.png')
            a=cur(p); p.get_by_label('Next picture').click(); p.wait_for_timeout(1900)
            ok('next',cur(p)!=a and p.locator('.st-hero-frame img').count()==1,cur(p))
        a=cur(p); p.get_by_label('Previous picture').click(); p.wait_for_timeout(300); p.get_by_label('Next picture').click(); p.wait_for_timeout(2500); ok('prev+next quickly returns',cur(p)==a and p.locator('.st-hero-frame img').count()==1)
        p.mouse.move(5,5)
        p.wait_for_timeout(10500); ok('changes by itself',cur(p)!=a)
        p.get_by_label('Pause').focus(); p.keyboard.press('Enter'); a=cur(p); p.wait_for_timeout(10000); ok('pause by keyboard holds',cur(p)==a and p.get_by_label('Play').count()==1)
        ok('no script errors',not err,err)
    c=b.new_context(reduced_motion='reduce'); p=c.new_page(); p.goto(U); a=cur(p); p.wait_for_timeout(10000); ok('reduced motion: still, no pause button',cur(p)==a and p.get_by_label('Pause').count()==0)
    p.get_by_label('Next picture').click(); p.wait_for_timeout(300); ok('reduced motion: next works',cur(p)!=a)
    c=b.new_context(java_script_enabled=False); p=c.new_page(); p.goto(U); i=p.locator('.st-hero-frame img'); ok('without JavaScript',i.count()==1 and i.is_visible())
