import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/parts/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width':1280,'height':900})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B+'ill56.html'); await pg.wait_for_load_state('networkidle'); await pg.wait_for_timeout(500)
        txt=await pg.inner_text('body')
        print('labels:', {k: txt.count(k) for k in ('readings agree','Machine-read','Read by AI','Check against the page','Read by Claude')})
        # ring 59 is low in the list: click and see the list scroll
        ring=pg.locator('circle.pp-dring[data-key="59"]').first
        await ring.scroll_into_view_if_needed(); await pg.wait_for_timeout(400)
        bb=await ring.bounding_box(); await pg.mouse.click(bb['x']+bb['width']/2,bb['y']+bb['height']/2); await pg.wait_for_timeout(1200)
        vis=await pg.evaluate("""(()=>{var r=document.querySelector('.pp-row.pp-on'), box=r.closest('.pp-table-scroll'); var a=r.getBoundingClientRect(), c=box.getBoundingClientRect(); return [r.textContent.replace(/\\s+/g,' ').slice(0,40), box.scrollTop, a.top>=c.top && a.bottom<=c.bottom]})()""")
        print('selected row, list scrollTop, row visible in list:', vis)
        # open a list page in the viewer and step
        await pg.evaluate("window.scrollTo(0,0)")
        tab=pg.locator('a.pp-tab[data-pdf="645"]').first; await tab.click(); await pg.wait_for_timeout(500)
        t0=await pg.inner_text('#pp-lightbox-t')
        await pg.click('#pp-lightbox-next'); await pg.wait_for_timeout(500); t1=await pg.inner_text('#pp-lightbox-t')
        await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(300); await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(500); t2=await pg.inner_text('#pp-lightbox-t')
        print('viewer:', t0, '| next:', t1, '| left x2:', t2)
        await pg.screenshot(path='/tmp/fl/lb.png')
        await pg.goto(B+'illa1.html'); await pg.wait_for_load_state('networkidle')
        await pg.evaluate("document.querySelector('a.pp-tab[data-pdf=\"31\"]').click()"); await pg.wait_for_timeout(400)
        await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(500); print('before 1-17:', await pg.inner_text('#pp-lightbox-t'))
        print('errors', errs); await b.close()
asyncio.run(main())
