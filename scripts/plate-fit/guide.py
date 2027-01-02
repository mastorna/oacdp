import sys
src=open('/home/claude/work/fitpage.py').read().split("with sync_playwright()")[0]; exec(src)
def g(p): return p.inner_text('#pp-guide')
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,h in((1280,900),(390,844)):
        c=b.new_context(viewport={'width':w,'height':h}); p=c.new_page(); err=[]; p.on('pageerror',lambda e:err.append(str(e)))
        def shot(n): p.locator('#pp-guide').screenshot(path=W+f'{n}{w}.png')
        p.goto(U+'parts/ill32.html'); card(p,'211 609 139 A'); ok(f'{w} no bus',"don’t mix" in g(p),g(p)); p.click('.pp-guide-size >> nth=1'); ok('no bus, measured: still no error',not err,err); shot('gn')
        p.goto(U+'your-bus.html'); p.fill('#st-bname','My 59'); p.fill('#st-bplate','06 11 9\n372 D23 139 166 181 544\nFR 231 SK 693 532400'); p.click('#st-bsave')
        p.goto(U+'parts/ill32.html'); card(p,'211 609 139 A'); t=g(p); ok('59: yes','Yes, this is the one.' in t and 'For My 59' in t,t); shot('gy')
        p.click('text=The whole set'); n=p.locator('.pp-guide-set li').count(); ok('set of 13',n==13,n); p.click('text=How to tell the three'); shot('gs')
        card(p,'211 609 139 B'); t=g(p); ok('59: takes A','My 59 takes 211 609 139 A instead' in t,t); shot('gi')
        p.click('#pp-guide .pp-guide-head .pp-var-pn'); ok('link opens A',p.inner_text('#pp-part-pn').endswith('139 A'),p.inner_text('#pp-part-pn'))
        p.click('.pp-guide-size >> nth=2'); t=g(p); ok('measured 55','has changed them' in t and p.inner_text('#pp-part-badges').split('\n')[0]=='Not for what you measured',[t,p.inner_text('#pp-part-badges')]); ok('focus kept',p.evaluate('document.activeElement.textContent').replace('\xa0',' ')=='55 mm'); shot('gm')
        p.goto(U+'parts/ill30.html'); card(p,'211 501 615 A'); t=g(p); ok('remembered on the rear drum page','55' in t and '211 501 615 E' in t,t)
        p.click('.pp-guide-size >> nth=2'); ok('unmeasure',"Yes, this is the one." in g(p),g(p))
        p.goto(U+'parts/ill32.html'); card(p,'211 609 279'); ok('pin: none listed','lists no part of this name' in g(p),g(p))
        card(p,'211 601 139'); ok('wheel: no block',not p.is_visible('#pp-guide'))
        card(p,'211 609 139 A'); p.click('text=The whole set') if not p.evaluate("document.querySelector('.pp-guide-more').open") else None
        p.click('#pp-guide a[href^="ill33"] >> nth=0'); p.wait_for_timeout(600); ok('set link opens the cylinder',p.inner_text('#pp-part-pn')=='211 611 069',p.inner_text('#pp-part-pn'))
        for a in p.eval_on_selector_all('#pp-guide a','a=>a.map(x=>x.href.split("#")[0])'):
            if p.request.get(a).status!=200: ok('link '+a,False)
        p.goto(U+'your-bus.html'); p.click('text=Edit >> nth=0'); p.fill('#st-bplate','02 5\n428 207\nUF 2653 WHITE 1108500'); p.click('#st-bsave')
        p.goto(U+'parts/ill32.html'); card(p,'211 609 139 A'); ok('428: measure','Measure before you buy' in g(p),g(p)); shot('g4')
        ok('no sideways scroll',p.evaluate('document.documentElement.scrollWidth<=innerWidth')); ok('no script errors',not err,err)
