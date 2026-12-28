# Opens every reader home page and a few pages of each, on desktop and phone; reports image loads and script errors.
import asyncio, sys, re
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/'
DOCS=sys.argv[1:] or ['5054part','5867part','ebersp','so42','wog69','wog72','solex','ba4']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w,h,nm in [(1280,900,'desk'),(390,844,'phone')]:
            pg=await (await b.new_context(viewport={'width':w,'height':h})).new_page()
            errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
            for d in DOCS:
                await pg.goto(B+d+'.html'); await pg.wait_for_timeout(200)
                links=await pg.eval_on_selector_all('.dr-list a','e=>e.map(x=>x.getAttribute("href"))')
                brief=await pg.eval_on_selector_all('.dr-brief-list a','e=>e.length')
                await pg.screenshot(path=f'/tmp/doc-{d}-{nm}.png')
                bad=0; checked=0
                for href in [links[0], links[len(links)//2], links[-1]]:
                    await pg.goto(B+href); await pg.wait_for_timeout(1200)
                    ok=await pg.eval_on_selector('.dr-img','e=>e.complete && e.naturalWidth>0')
                    checked+=1; bad+= (not ok)
                print(nm,d,'rows',len(links),'brief',brief,'images ok',checked-bad,'of',checked)
            print(nm,'errors',errs)
        await b.close()
asyncio.run(main())
