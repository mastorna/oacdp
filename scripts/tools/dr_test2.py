import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width':1280,'height':900})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B+'progref61.html#fb'); await pg.wait_for_load_state(); await pg.wait_for_timeout(300)
        print('alias ->', pg.url)
        await pg.goto(B+'progref4061.html'); await pg.fill('#dr-q','brakes'); await pg.wait_for_timeout(100); print('brakes:', await pg.text_content('.dr-count'))
        gone = await pg.text_content('.dr-gone'); print('missing row:', ' '.join(gone.split()))
        for a in ['#fp','#qc','#fb','#qb']:
            await pg.goto(B+'progref4061.html'+a); print(a, await pg.evaluate(f"!!document.getElementById('{a[1:]}')"))
        await pg.goto(B+'progref6268-p/b001.html'); i=await pg.eval_on_selector('.dr-img','e=>[e.naturalWidth,e.complete]'); print('6268 img',i)
        for d in ['damage','progref4061','progref6268']:
            await pg.goto(B+d+'.html'); n=await pg.eval_on_selector_all('.dr-list a','e=>e.length'); print(d,'links',n)
        print('errors', errs)
        await b.close()
asyncio.run(main())
