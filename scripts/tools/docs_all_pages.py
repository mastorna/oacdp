# reader test: images served from the local copies in place of GitHub Pages (the shell can't reach it)
import asyncio,sys,os,re
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/'; IMG='/home/claude/dl/docs-img/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w,h,nm in [(1280,900,'desk'),(390,844,'phone')]:
            c=await b.new_context(viewport={'width':w,'height':h},has_touch=nm=='phone',is_mobile=nm=='phone',device_scale_factor=2 if nm=='phone' else 1)
            async def serve(r):
                f=IMG+r.request.url.split('/oacdp-page-images/')[1]
                await (r.fulfill(path=f,content_type='image/webp') if os.path.exists(f) else r.abort())
            await c.route('**/oacdp-page-images/**',serve)
            pg=await c.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
            for d in sys.argv[1:]:
                await pg.goto(B+d+'.html')
                links=await pg.eval_on_selector_all('.dr-list a','e=>e.map(x=>x.getAttribute("href"))')
                over=await pg.evaluate('document.documentElement.scrollWidth-innerWidth')
                await pg.screenshot(path=f'/tmp/v/{d}-{nm}.png')
                uniq=list(dict.fromkeys(l for l in links if '-p/' in l)); bad=[];wide=[]
                for i,href in enumerate(uniq):
                    await pg.goto(B+href)
                    try: await pg.wait_for_function("(()=>{const e=document.querySelector('.dr-img');return e&&e.complete&&e.naturalWidth>0&&e.naturalWidth==e.getAttribute('width')})()",timeout=4000)
                    except Exception: bad.append(href)
                    if await pg.evaluate('document.documentElement.scrollWidth-innerWidth')>0: wide.append(href)
                    if i==len(uniq)//2: await pg.screenshot(path=f'/tmp/v/{d}-page-{nm}.png')
                # walk next from first page to last
                await pg.goto(B+uniq[0]); n=1
                while await pg.query_selector('a[data-key=next]'):
                    await pg.goto(await pg.eval_on_selector('a[data-key=next]','e=>e.href')); n+=1
                print(nm,d,'links',len(links),'pages',len(uniq),'walk',n,'bad',bad,'sideways',over,wide[:3])
            print(nm,'script errors',errs)
        await b.close()
asyncio.run(main())
