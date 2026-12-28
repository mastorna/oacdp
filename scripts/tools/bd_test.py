import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/parts/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width':1280,'height':900})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B+'index.html'); await pg.wait_for_load_state('networkidle')
        await pg.screenshot(path='/tmp/fl/bd-home.png')
        await pg.fill('#pp-erafind-in','20-104 512'); await pg.click('#pp-erafind button'); await pg.wait_for_load_state('networkidle')
        print('chassis 20-104 512 ->', pg.url)
        await pg.screenshot(path='/tmp/fl/bd-shelf.png', full_page=True)
        await pg.goto(B+'bt20.html'); await pg.wait_for_load_state('networkidle'); await pg.wait_for_timeout(600)
        ring=pg.locator('circle.pp-dring[data-key="2"]').first; await ring.scroll_into_view_if_needed(); await pg.wait_for_timeout(400); bb=await ring.bounding_box()
        await pg.mouse.click(bb['x']+bb['width']/2,bb['y']+bb['height']/2); await pg.wait_for_timeout(900)
        print('chip/card:', await pg.evaluate("(document.querySelector('.pp-row.pp-on')||{}).textContent"))
        await pg.screenshot(path='/tmp/fl/bd-bt20.png')
        audit=await pg.evaluate("[document.querySelectorAll('circle.pp-dring').length, document.querySelectorAll('circle.pp-dring-norow').length]")
        print('rings, without row:', audit)
        await pg.goto(B+'bt21.html'); await pg.wait_for_load_state('networkidle')
        print('bt21 rings, without row:', await pg.evaluate("[document.querySelectorAll('circle.pp-dring').length, [...document.querySelectorAll('circle.pp-dring-norow')].map(c=>c.dataset.key)]"))
        await pg.goto(B+'ill32.html'); await pg.wait_for_load_state('networkidle')
        print('ill32 link:', await pg.evaluate("(document.querySelector('.pp-era-link a')||{}).textContent"), await pg.evaluate("(document.querySelector('.pp-era')||{}).textContent"))
        print('errors', errs); await b.close()
asyncio.run(main())
