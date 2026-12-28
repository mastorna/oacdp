import asyncio, json, sys
from playwright.async_api import async_playwright
BASE='http://127.0.0.1:4100/parts/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width':1440,'height':1000})
        errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
        import re
        await pg.goto(BASE+'index.html'); await pg.screenshot(path='/home/claude/work/shots/index.png', full_page=False)
        links = await pg.eval_on_selector_all('a[href$=".html"]', 'els=>[...new Set(els.map(e=>e.getAttribute("href")))]')
        ill = [l for l in links if re.match(r'^(ill|unmatched)', l)]
        bad=[]
        for l in ill:
            r = await pg.goto(BASE+l)
            if not r or r.status!=200: bad.append((l, r.status if r else None)); continue
            imgs = await pg.eval_on_selector_all('img', 'els=>els.filter(e=>e.complete && e.naturalWidth===0).map(e=>e.getAttribute("src"))')
            rows = await pg.eval_on_selector_all('table tr, [data-row]', 'els=>els.length')
            if imgs: bad.append((l,'broken img',imgs[:3]))
        for l in ['ill32.html','ill1.html','ill46.html']:
            await pg.goto(BASE+l); await pg.wait_for_timeout(600)
            await pg.screenshot(path='/home/claude/work/shots/'+l.replace('.html','.png'))
        m = await b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
        await m.goto(BASE+'ill32.html'); await m.wait_for_timeout(600); await m.screenshot(path='/home/claude/work/shots/ill32-phone.png')
        print(json.dumps({'illustration_pages':len(ill),'bad':bad,'errors':errs[:10]},indent=1))
        await b.close()
asyncio.run(main())
