import asyncio, json
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        out={}
        for name,kw in (('desk',dict(viewport={'width':1440,'height':900})),('phone',dict(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True))):
            ctx=await b.new_context(**kw); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
            await pg.goto(B+'parts/ill2.html'); await pg.wait_for_timeout(300)
            # full screen
            await pg.click('[data-dact="full"]'); await pg.wait_for_timeout(400)
            r=await pg.evaluate("(()=>{const s=document.getElementById('pp-dstage');const v=document.getElementById('pp-dsvg').getBoundingClientRect();return [s.classList.contains('pp-full'), Math.round(v.width), Math.round(v.height), innerWidth, innerHeight]})()")
            out[name+' full on (class, svg w,h, win w,h)']=r
            await pg.screenshot(path=f'/home/claude/work/shots/f-{name}-full.png')
            # tap a ring with a leader while full screen
            k=await pg.evaluate("(()=>{const l=document.querySelector('.pp-dleader');return l&&l.getAttribute('data-key')})()")
            ring=await pg.query_selector(f'.pp-dring[data-key="{k}"]')
            if name=='phone': await ring.tap(force=True)
            else: await ring.click(force=True)
            await pg.wait_for_timeout(900)
            out[name+' leader key tapped']=[k, await pg.evaluate(f"document.querySelector('.pp-dleader[data-key=\"{k}\"]').classList.contains('pp-sel')"), await pg.evaluate(f"!!document.querySelector('.pp-dend.pp-sel')"), (await pg.inner_text('#pp-chip-k'))]
            await pg.screenshot(path=f'/home/claude/work/shots/f-{name}-sel.png')
            await pg.click('[data-dact="full"]'); await pg.wait_for_timeout(300)
            out[name+' full off']=await pg.evaluate("document.getElementById('pp-dstage').classList.contains('pp-full')")
            # dashed ring on 1a1
            await pg.goto(B+'parts/ill1a1.html'); await pg.wait_for_timeout(300)
            dr=await pg.query_selector('.pp-dring-norow')
            if name=='phone': await dr.tap(force=True)
            else: await dr.click(force=True)
            await pg.wait_for_timeout(500)
            out[name+' dashed ring']=await pg.inner_text('#pp-chip-t')
            out[name+' errors']=errs
            await ctx.close()
        pg=await b.new_page()
        for q in ('211 609 105','211609105','brake drum'):
            await pg.goto(B+'parts/search.html?q='+q); await pg.wait_for_timeout(900)
            res=await pg.evaluate("(()=>{const a=[...document.querySelectorAll('#pp-results a, .pp-results a, main a')].filter(a=>a.href.includes('ill'));return [a.length, a[0]&&a[0].getAttribute('href')]})()")
            out['search '+q]=res
        await pg.goto(B+'parts/ill32.html'); txt=await pg.inner_text('body')
        out['ill32 labels']=[s for s in ('read by AI','Machine-read, readings agree','Machine-read, needs checking','Read by AI') if s in txt]
        await pg.goto(B+'parts/ill2.html'); t2=await pg.inner_text('body')
        out['ill2 labels']=[s for s in ('Machine-read, readings agree','Machine-read, needs checking') if s in t2]
        print(json.dumps(out,indent=1)); await b.close()
asyncio.run(main())
