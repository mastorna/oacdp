import asyncio, json
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        errs=[]
        pg=await b.new_page(viewport={'width':1440,'height':900})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B+'index.html'); await pg.screenshot(path='/home/claude/work/shots/s-home.png', full_page=True)
        # add a bus
        await pg.goto(B+'your-bus.html'); await pg.fill('#st-bname','The Samba'); await pg.select_option('#st-bmodel','241 Micro Bus De Luxe'); await pg.fill('#st-bchassis','20-100 000'); await pg.click('text=Add bus')
        await pg.fill('#st-bname','Barndoor'); await pg.fill('#st-bchassis','1 144 300'); await pg.click('text=Add bus')
        await pg.screenshot(path='/home/claude/work/shots/s-bus.png', full_page=True)
        chip=await pg.inner_text('#st-chip')
        await pg.goto(B+'library.html'); await pg.click('text=Type 1'); cnt=await pg.inner_text('#st-libcount')
        await pg.screenshot(path='/home/claude/work/shots/s-lib.png', full_page=True)
        await pg.goto(B+'parts/ill32.html'); await pg.wait_for_timeout(500); ch=await pg.input_value('#pp-chassis'); fit=await pg.inner_text('#pp-chassis-msg')
        await pg.goto(B+'index.html'); await pg.wait_for_timeout(300); await pg.screenshot(path='/home/claude/work/shots/s-home2.png')
        m=await b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
        await m.goto(B+'index.html'); await m.screenshot(path='/home/claude/work/shots/s-phone.png', full_page=False)
        # link check of new pages
        bad=[]
        for path in ['index.html','library.html','your-bus.html','parts/index.html']:
            await pg.goto(B+path)
            hrefs=await pg.eval_on_selector_all('a[href]','els=>els.map(e=>e.href).filter(h=>h.startsWith(location.origin))')
            for h in sorted(set(hrefs)):
                r=await pg.request.get(h.split('#')[0])
                if r.status!=200: bad.append((path,h,r.status))
        print(json.dumps({'chip':chip,'lib_type1':cnt,'ill32_chassis':ch,'fit':fit,'errors':errs,'bad_links':bad[:20],'bad_count':len(bad)},indent=1))
        await b.close()
asyncio.run(main())
