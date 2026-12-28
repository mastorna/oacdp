import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(viewport={'width':1440,'height':1000})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:4101/parts/ill47a47.html'); await pg.wait_for_timeout(300)
        rows=await pg.query_selector_all('button.pp-row, .pp-rows button, tr button')
        print(len(rows),'row buttons')
        await rows[3].click(); await pg.wait_for_timeout(900)
        print(await pg.inner_text('#pp-chip-k'), await pg.inner_text('#pp-chip-t'), errs)
        await pg.screenshot(path='/home/claude/work/shots/d-ill47.png')
        await b.close()
asyncio.run(main())
