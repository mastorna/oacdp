import asyncio, json, glob, os
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/parts/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':1440,'height':1000})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        out=[]
        files=sorted(os.path.basename(f) for f in glob.glob('/home/claude/work/site2/parts/ill*.html'))
        for f in files:
            errs.clear()
            await pg.goto(B+f); await pg.wait_for_timeout(150)
            has=await pg.query_selector('#pp-dsvg')
            info={'f':f,'drawing':bool(has)}
            if has:
                info['rings']=await pg.eval_on_selector_all('.pp-dring','e=>e.length')
                info['shapes']=await pg.eval_on_selector_all('.pp-dpart','e=>e.length')
                # click the first row whose key has a ring
                k=await pg.eval_on_selector('.pp-dring','e=>e.getAttribute("data-key")')
                row=await pg.query_selector('.pp-dring[data-key="%s"]'%k)
                await row.click(force=True); await pg.wait_for_timeout(900)
                info['chip']=(await pg.inner_text('#pp-chip-k'))+' '+(await pg.inner_text('#pp-chip-t'))[:30]
                info['cam']=await pg.eval_on_selector('#pp-dcam','e=>e.style.transform')[:0] if False else await pg.eval_on_selector('#pp-dcam','e=>e.style.transform.slice(0,40)')
            info['errors']=list(errs)
            out.append(info)
            if f in ('ill42.html','ill1a1.html','ill38a38b38c38.html','ill6.html'):
                await pg.screenshot(path='/home/claude/work/shots/d-'+f.replace('.html','.png'))
        print(json.dumps([o for o in out if o['errors']],indent=0)[:1500])
        print(sum(o['drawing'] for o in out),'of',len(out),'pages have drawings')
        for o in out:
            if o['drawing']: print(o['f'],o['rings'],o['shapes'],o.get('chip'))
        await b.close()
asyncio.run(main())
