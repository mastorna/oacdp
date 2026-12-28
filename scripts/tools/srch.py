import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(); out={}
        for q in ('211 609 139 A','211609139A','211609139'):
            await pg.goto('http://127.0.0.1:4101/parts/search.html?q='+q); await pg.wait_for_timeout(900)
            out[q]=await pg.evaluate("(()=>{const a=[...document.querySelectorAll('main a')].filter(a=>a.href.includes('ill'));return [a.length, a[0]&&a[0].getAttribute('href')]})()")
        await pg.goto('http://127.0.0.1:4101/parts/ill32.html#row-ill32-6-5-01') ; await pg.wait_for_timeout(600)
        href=out['211 609 139 A'][1]
        if href:
            await pg.goto('http://127.0.0.1:4101/parts/'+href); await pg.wait_for_timeout(900)
            out['opened row selected']=await pg.evaluate("(()=>{const r=document.querySelector('.pp-row.pp-on, [aria-pressed=\"true\"].pp-row, tr.pp-sel, .pp-sel');return r? r.textContent.trim().slice(0,60):null})()")
            out['chip']=await pg.inner_text('#pp-part-k') if await pg.query_selector('#pp-part-k') else None
        print(json.dumps(out,indent=1)); await b.close()
asyncio.run(main())
