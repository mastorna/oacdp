import sys, asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': int(sys.argv[3]) if len(sys.argv)>3 else 1280, 'height': 900})
        await pg.goto('http://127.0.0.1:4101/' + sys.argv[1]); await pg.wait_for_timeout(800)
        await pg.screenshot(path=sys.argv[2], full_page=False)
        await b.close()
asyncio.run(main())
