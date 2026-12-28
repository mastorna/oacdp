import asyncio, json
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/'
CLS='''new Promise(r=>{let v=0;new PerformanceObserver(l=>{for(const e of l.getEntries()) if(!e.hadRecentInput) v+=e.value}).observe({type:'layout-shift',buffered:true});setTimeout(()=>r(v),1500)})'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        out={}
        for name,vp in (('desk',{'width':1440,'height':900}),('phone',{'width':390,'height':844})):
            pg=await b.new_page(viewport=vp, device_scale_factor=2 if name=='phone' else 1, has_touch=(name=='phone'), is_mobile=(name=='phone'))
            for path in ('index.html','library.html','parts/index.html','parts/ill2.html'):
                await pg.goto(B+path); await pg.wait_for_load_state('load')
                out[f'{name} cls {path}']=round(await pg.evaluate(CLS),3)
                hb=await pg.evaluate("(()=>{const h=document.querySelector('header');const r=h.getBoundingClientRect();return [Math.round(r.height), getComputedStyle(document.body).fontFamily.slice(0,30)]})()")
                out[f'{name} header {path}']=hb
                await pg.screenshot(path=f'/home/claude/work/shots/b-{name}-{path.replace("/","_")}.png', clip={'x':0,'y':0,'width':vp['width'],'height':220})
            # library tap
            await pg.goto(B+'library.html')
            card=await pg.query_selector('.st-doc')
            href=await card.get_attribute('href')
            try:
                if name=='phone': await card.tap()
                else: await card.click()
                await pg.wait_for_timeout(800)
            except Exception as e: out[f'{name} lib err']=str(e)[:200]
            out[f'{name} library tap -> ']=[href, pg.url]
            # ill2 fit button and ring tap
            await pg.goto(B+'parts/ill2.html'); await pg.wait_for_timeout(400)
            bar=await pg.evaluate("(()=>{const d=document.getElementById('pp-dbar');return d?[d.hidden, getComputedStyle(d).display]:null})()")
            out[f'{name} ill2 bar']=bar
            btn=await pg.query_selector('[data-dact="fit"]')
            out[f'{name} ill2 fit visible']=await btn.is_visible() if btn else None
            await b.new_context()
        print(json.dumps(out,indent=1))
        await b.close()
asyncio.run(main())
