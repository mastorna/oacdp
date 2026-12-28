import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width':1280,'height':900})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B+'damage.html'); await pg.fill('#dr-q','sealing'); await pg.wait_for_timeout(200)
        n=await pg.eval_on_selector_all('.dr-list li:not([hidden])','e=>e.length')
        secs=await pg.eval_on_selector_all('.dr-sec:not([hidden])','e=>e.map(x=>x.textContent)')
        print('sealing:',n,'pages; sections shown',secs, await pg.text_content('.dr-count'))
        await pg.fill('#dr-q','crankcase'); await pg.wait_for_timeout(100)
        print('crankcase:', await pg.text_content('.dr-count'))
        # old anchors
        for a in ['#q1','#f8a','#full','#quick','#f0']:
            await pg.goto(B+'damage.html'+a); ok=await pg.evaluate(f"!!document.getElementById('{a[1:]}')"); print(a, ok)
        # reader keys
        await pg.goto(B+'damage-p/01-002.html')
        async with pg.expect_navigation(): await pg.keyboard.press('ArrowRight')
        print('after ArrowRight:', pg.url)
        
        async with pg.expect_navigation(): await pg.keyboard.press('ArrowLeft')
        print('after ArrowLeft:', pg.url)
        await pg.click('[data-z="in"]'); t=await pg.eval_on_selector('.dr-img','e=>e.style.transform'); print('zoom:',t)
        # 2 taps from home to a page: tap group chip, tap page
        await pg.goto(B+'damage.html'); await pg.click('.dr-groups a[href="#f6"]'); await pg.click('#f6 .dr-list a >> nth=2'); print('2 taps ->', pg.url)
        # no JS
        c = await b.new_context(java_script_enabled=False); q = await c.new_page()
        await q.goto(B+'damage-p/09-030.html'); print('noJS img:', await q.eval_on_selector('.dr-img','e=>e.complete && e.naturalWidth'), 'next link', await q.get_attribute('a[rel=next]','href'))
        print('errors', errs)
        await b.close()
asyncio.run(main())
