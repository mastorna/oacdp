import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page()
        await pg.goto('http://127.0.0.1:4101/parts/ill32.html#row-ill32-6-6-02'); await pg.wait_for_timeout(900)
        print(await pg.evaluate("(()=>{const r=document.querySelector('.pp-row[aria-pressed=\"true\"]');return [r&&r.id, r&&r.textContent.replace(/\\s+/g,' ').trim().slice(0,70), document.getElementById('pp-part-pn')&&document.getElementById('pp-part-pn').textContent]})()"))
        await b.close()
asyncio.run(main())
