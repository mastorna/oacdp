import asyncio, sys
from playwright.async_api import async_playwright
B=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:4101/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w,h,name in [(1280,900,'desk'),(390,844,'phone')]:
            ctx = await b.new_context(viewport={'width':w,'height':h})
            pg = await ctx.new_page()
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(B+'parts/ill32.html#row-ill32-6-7-06')
            await pg.wait_for_timeout(500)
            vis = await pg.evaluate("!document.getElementById('pp-hist').hidden")
            n = await pg.eval_on_selector_all("#pp-hist-list > li.pp-hist-v",'e=>e.length')
            r = await pg.eval_on_selector_all("#pp-hist-list > li.pp-hist-ref",'e=>e.length')
            add = await pg.evaluate("!document.getElementById('pp-hist-addbus').hidden")
            fits = await pg.eval_on_selector_all('.pp-hist-fits','e=>e.length')
            print(name,'browse: shown',vis,'versions',n,'refinements',r,'add-bus button',add,'marked',fits)
            await pg.eval_on_selector('#pp-hist','e=>e.scrollIntoView()')
            await pg.screenshot(path=f'/tmp/hist-{name}-browse.png')
            await pg.fill('#pp-chassis','20-150 000'); await pg.wait_for_timeout(300)
            fits = await pg.eval_on_selector_all('.pp-hist-fits .pp-var-pn','e=>e.map(x=>x.textContent)')
            add = await pg.evaluate("!document.getElementById('pp-hist-addbus').hidden")
            print(name,'chassis 20-150 000: marked',fits,'add-bus button',add)
            await pg.eval_on_selector('#pp-hist','e=>e.scrollIntoView()')
            await pg.screenshot(path=f'/tmp/hist-{name}-bus.png')
            await pg.fill('#pp-chassis','20-050 000'); await pg.wait_for_timeout(300)
            print(name,'chassis 20-050 000: marked', await pg.eval_on_selector_all('.pp-hist-fits .pp-var-pn','e=>e.map(x=>x.textContent)'))
            await pg.fill('#pp-chassis',''); await pg.wait_for_timeout(200)
            # every link in the panel
            links = await pg.eval_on_selector_all('#pp-hist a','e=>e.map(x=>x.href)')
            print(name,'links', len(links), sorted(set(l.split('/')[-1] for l in links)))
            # rear brake cable
            await pg.goto('about:blank'); await pg.goto(B+'parts/ill32.html#row-ill32-6-11-12'); await pg.wait_for_timeout(400)
            print(name,'cable versions', await pg.eval_on_selector_all('#pp-hist-list > li.pp-hist-v .pp-var-pn','e=>e.map(x=>x.textContent)'))
            print(name,'errors', errs)
            await ctx.close()
        await b.close()
asyncio.run(main())
