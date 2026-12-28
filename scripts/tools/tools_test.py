import asyncio, sys
from playwright.async_api import async_playwright
B=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:4101/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w,h,name in [(1280,900,'desk'),(390,844,'phone')]:
            pg = await (await b.new_context(viewport={'width':w,'height':h})).new_page()
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(B+'tools.html'); await pg.wait_for_timeout(300)
            n=await pg.eval_on_selector_all('.dt-tool','e=>e.length')
            await pg.check('#dt-type2'); await pg.wait_for_timeout(100)
            print(name,'tools',n,'type 2 count:', await pg.text_content('.dr-count'))
            await pg.click('.dt-area[data-area="Brakes, Wheels and Tyres"]'); await pg.wait_for_timeout(100)
            print(name,'type2+brakes:', await pg.text_content('.dr-count'), await pg.eval_on_selector_all('.dt-tool:not([hidden]) .dt-num','e=>e.map(x=>x.textContent)'))
            await pg.screenshot(path=f'/tmp/tools-{name}.png', full_page=False)
            await pg.uncheck('#dt-type2'); await pg.click('.dt-area[data-area=""]')
            await pg.fill('#dr-q','759'); await pg.wait_for_timeout(100)
            print(name,'search 759:', await pg.eval_on_selector_all('.dr-list li:not([hidden]) .dr-desc','e=>e.map(x=>x.textContent.trim())'))
            await pg.fill('#dr-q','')
            await pg.click('#vw759 .dt-main'); await pg.wait_for_timeout(500)
            print(name,'reader:', await pg.title(), await pg.eval_on_selector('.dr-img','e=>[e.naturalWidth,e.src.split("/").slice(-2).join("/")]'))
            await pg.screenshot(path=f'/tmp/tools-{name}-reader.png')
            print(name,'errors',errs)
        await b.close()
asyncio.run(main())
