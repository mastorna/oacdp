import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/parts/'
CASES=[('illa18.html','A 48'),('illa18.html','A 85'),('illa1.html','A 72'),('ill1.html','61'),('ill56.html','31')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width':1280,'height':900})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        cur=None
        for page,k in CASES:
            if True:
                await pg.goto(B+page); await pg.wait_for_load_state('networkidle'); await pg.wait_for_timeout(400); cur=page
            ring=pg.locator(f'circle.pp-dring[data-key="{k}"]').first
            await ring.scroll_into_view_if_needed(); await pg.wait_for_timeout(500)
            bb=await ring.bounding_box()
            await pg.mouse.click(bb['x']+bb['width']/2, bb['y']+bb['height']/2); await pg.wait_for_timeout(700)
            sel=await pg.evaluate("(()=>{var s=document.querySelector('.pp-sel'); return s? s.textContent.replace(/\\s+/g,' ').trim().slice(0,90):null})()")
            chip=await pg.evaluate("(()=>{var c=document.getElementById('pp-dchip'); return c&&!c.hidden? document.getElementById('pp-chip-t').textContent:null})()")
            print(f'{page:12} {k:5} row: {sel}  chip: {chip}')
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        print('errors', errs)
        await b.close()
asyncio.run(main())
