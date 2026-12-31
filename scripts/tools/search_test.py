from playwright.sync_api import sync_playwright
import json,random
B='http://127.0.0.1:8099/parts/'
j=json.load(open('/home/claude/work/site-local/parts/search-index.json'))
with sync_playwright() as p:
    try: b=p.chromium.launch()
    except Exception as e:
        import glob; ex=(glob.glob('/opt/**/chrome',recursive=True)+glob.glob('/root/.cache/**/chrome',recursive=True)+['/usr/bin/chromium'])[0]; b=p.chromium.launch(executable_path=ex)
    for w,h in((1280,900),(390,844)):
        c=b.new_context(viewport={'width':w,'height':h}); g=c.new_page(); errs=[]
        g.on('pageerror',lambda e:errs.append(str(e)))
        def go(q): g.goto(B+'search.html?q='+q); g.wait_for_function("document.querySelector('#pp-search-status').textContent.match(/part|result/i)&&!document.querySelector('#pp-search-status').textContent.match(/Loading/)")
        for n,q in(('both','211601139'),('short','601131'),('several','609209'),('drum','brake drum'),('none','999601131')):
            go(q); g.wait_for_timeout(150); g.screenshot(path=f'/home/claude/work/s-{n}-{w}.png')
            print(w,q,g.inner_text('#pp-search-status'),'overflow',g.evaluate("document.documentElement.scrollWidth-innerWidth"))
        go('brake drum'); g.locator('#pp-bus-filter label').nth(1).click(); print(g.inner_text('#pp-search-status'),g.url)
        g.focus('#pp-bus-filter input:checked'); g.keyboard.press('ArrowRight'); print('arrow',g.inner_text('#pp-search-status'))
        go('N 11 008 3'); print('places shown/total',g.locator('.pp-places li:visible').count(),g.locator('.pp-places li').count())
        go('windshield'); g.click('#pp-more'); print('more',g.locator('.pp-result').count(),g.inner_text('#pp-search-status'))
        g.fill('#pp-chassis','1096270'); g.wait_for_timeout(200); print(g.inner_text('#pp-mine'),'|',g.locator('.pp-result').first.inner_text()[:60].replace('\n',' / '))
        g.fill('#pp-chassis','20-100 000'); g.wait_for_timeout(200); print(g.inner_text('#pp-mine'),'|',g.locator('.pp-result').first.inner_text()[:60].replace('\n',' / '))
        g.fill('#pp-chassis','')
        random.seed(5); ok=0; S=random.sample([r for r in j['rows'] if j['pages'][r[3]][3]=='b'],30)+random.sample([r for r in j['rows'] if j['pages'][r[3]][3]=='l'],30)
        for r in S:
            pg=j['pages'][r[3]]; g.goto('about:blank'); g.goto(B+pg[0]+'.html#row-'+r[0]); 
            try: g.wait_for_selector('.pp-row.pp-on',timeout=4000); on=g.get_attribute('.pp-row.pp-on','id'); t=g.inner_text('.pp-row.pp-on'); vis=g.evaluate("(()=>{var b=document.querySelector('.pp-row.pp-on').getBoundingClientRect();return b.bottom>0&&b.top<innerHeight})()")
            except Exception as e: on=None;t='';vis=None
            if on=='row-'+r[0] and (not r[1] or ' '.join(r[1].split()) in ' '.join(t.split())): ok+=1
            else: print('BAD',pg,r[:3],on)
        print(w,'opened with the part selected',ok,'/',len(S),'errors',errs)
    b.close()
