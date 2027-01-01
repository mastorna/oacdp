import threading,http.server,functools,json
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/work/site-demo')); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}/'; W='/home/claude/work/'
def ok(n,c,x=''): print('OK  ' if c else 'FAIL',n,'' if c else x)
def card(p,pn):
    p.evaluate("pn=>{const i=JSON.parse(document.getElementById('pp-data').textContent).rows.findIndex(r=>r.pn===pn);document.querySelector('.pp-row[data-i=\"'+i+'\"]').click()}",pn); p.wait_for_timeout(150)
    return p.inner_text('#pp-part-badges').split('\n')[0], p.inner_text('#pp-part-why') if p.is_visible('#pp-part-why') else ''
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,h in((1280,900),(390,844)):
        c=b.new_context(viewport={'width':w,'height':h}); p=c.new_page(); err=[]; p.on('pageerror',lambda e:err.append(str(e)))
        p.goto(U+'your-bus.html'); p.fill('#st-bname','Samba'); p.fill('#st-bplate','08 04\n378 081 082 139\nUT 251 MGR PW\n1096200')
        ok(f'{w} plate fills model and chassis',p.input_value('#st-bmodel')=='251' and p.input_value('#st-bchassis')=='1 096 200',[p.input_value('#st-bmodel'),p.input_value('#st-bchassis')])
        ok('reads the date','8 April 1963' in p.inner_text('#st-bread'),p.inner_text('#st-bread')); ok('no engine question',not p.is_visible('#st-b15l'))
        p.screenshot(path=W+f'yb{w}.png',full_page=True); p.click('#st-bsave')
        ok('saved','Saved Samba' in p.inner_text('#st-busmsg')); ok('no sideways scroll',p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        p.goto(U+'parts/ill32.html'); a=card(p,'211 609 139 A'); z=card(p,'211 609 139 B')
        ok('139 A fits',a[0]=='Fits your bus',a); ok('139 B not, with reason',z[0]=='Not for your bus' and '1500' in z[1],z); ok('band names the bus','Samba, model 251' in p.inner_text('#pp-chassis-msg'),p.inner_text('#pp-chassis-msg')); ok('no question',not p.is_visible('#pp-ask'))
        h=p.inner_text('#pp-hist-list') if p.is_visible('#pp-hist') else ''; ok('history marks one',h.count('Fits your bus')==1,h[:400])
        p.evaluate("document.getElementById('pp-part-body').scrollIntoView()"); p.screenshot(path=W+f'card{w}.png')
        # edit: another bus through Edit
        p.goto(U+'your-bus.html'); p.click('text=Edit >> nth=0'); ok('edit loads the plate',p.input_value('#st-bplate').startswith('08 04') and p.inner_text('#st-bsave')=='Save changes')
        p.fill('#st-bplate','02 5\n428 207\nUF 2653 WHITE 1108500'); ok('new plate replaces what it filled',p.input_value('#st-bmodel')in('265',),p.input_value('#st-bmodel')); 
        ok('engine question shows',p.is_visible('#st-b15l')); p.click('#st-bsave'); ok('still one bus',p.locator('#st-buslist li').count()==1)
        p.goto(U+'parts/ill32.html'); a=card(p,'211 609 139 A'); z=card(p,'211 609 139 B'); ok('428: both depend',a[0]==z[0]=='Depends',[a,z]); ok('question in the band',p.is_visible('#pp-ask'))
        p.evaluate('scrollTo(0,0)'); p.screenshot(path=W+f'ask{w}.png')
        p.click('.pp-ask-btn >> text=Yes'); a=p.inner_text('#pp-part-badges').split('\n')[0]; ok('answer Yes: B fits at once',a=='Fits your bus',a); ok('focus kept',p.evaluate('document.activeElement.textContent')=='Yes')
        p.reload(); ok('answer remembered',card(p,'211 609 139 A')[0]=='Not for your bus')
        # a typed number that isn't the saved bus
        p.fill('#pp-chassis','215 098 400'); a=card(p,'211 609 139 B'); ok('nine digits work',a[0]=='Fits your bus' and 'Showing fit for chassis 215' in p.inner_text('#pp-chassis-msg'),[a,p.inner_text('#pp-chassis-msg')])
        ok('asks for the model',p.is_visible('.pp-ask-more')); p.fill('#pp-chassis',''); ok('empty: no labels',p.locator('.pp-row .pp-fit-yes').count()==0)
        p.goto(U+'parts/bt20.html'); ok('barndoor page opens',not err,err); p.fill('#pp-chassis','20-050 000'); ok('barndoor labels',p.locator('.pp-row .pp-fit-yes').count()>0)
        p.goto(U+'changes.html'); ok('changes page',p.is_visible('#ch-bus')); p.goto(U+'parts/search.html?q=609+139'); p.wait_for_timeout(1200); p.goto(U+'parts/unmatched-1.html'); p.fill('#pp-chassis','1 096 200')
        p.goto(U+'how-built.html'); ok('no script errors',not err,err)
        if w==390: ok('phone width',p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
