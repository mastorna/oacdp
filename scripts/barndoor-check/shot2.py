import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':1280,'height':850}); await pg.goto('http://127.0.0.1:4101/parts/bt21.html'); await pg.wait_for_timeout(600)
        await pg.evaluate("k=>document.querySelector(`circle.pp-dring[data-key=\"${k}\"]`).dispatchEvent(new MouseEvent('click',{bubbles:true}))",'35'); await pg.wait_for_timeout(600)
        await pg.evaluate("scrollTo(0,document.querySelector('circle.pp-dring').closest('svg').getBoundingClientRect().top+scrollY-90)"); await pg.wait_for_timeout(300)
        await pg.screenshot(path='/tmp/bd/q2.png'); await b.close()
asyncio.run(main())
