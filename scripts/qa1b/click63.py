import asyncio,glob,re
from playwright.async_api import async_playwright
P=sorted(re.search(r'(ill[^/]*)\.html',f)[1] for f in glob.glob('site-demo/parts/ill*.html'))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); T={}
        for w,h in((1280,900),(390,844)):
            pg=await b.new_page(viewport={'width':w,'height':h}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); t=[0,0,0,0]
            await pg.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url else r.abort())
            for s in P:
                await pg.goto(f'http://127.0.0.1:4101/parts/{s}.html'); await pg.wait_for_timeout(300)
                r=await pg.evaluate("""async()=>{const R=[...document.querySelectorAll('circle.pp-dring')];let ok=0,bad=[],lit=0;
                 for(const c of R){c.dispatchEvent(new MouseEvent('click',{bubbles:true}));await new Promise(r=>setTimeout(r,8));
                  const k=c.dataset.key,t=(document.getElementById('pp-part-k')||{}).textContent||'';
                  if(document.querySelector('.pp-dpart.pp-sel'))lit++;
                  if(document.querySelector('.pp-row.pp-on')&&(t.startsWith('Key '+k+' ')||t==='Key '+k))ok++;else bad.push(k)}
                 return {n:R.length,ok,bad,lit,wide:document.documentElement.scrollWidth-innerWidth}}""")
                t[0]+=r['n'];t[1]+=r['ok'];t[2]+=r['lit'];t[3]=max(t[3],r['wide'])
                if r['bad'] and w==1280: print(s,r['n'],r['bad'],flush=True)
            print(w,'pages',len(P),'rings, right row, part lit, too wide',t,'errors',errs[:3],flush=True)
        for s,k,w in(('ill42','35',1280),('ill22','44',1280),('ill60','1',390),('ill8','5',390)):
            pg=await b.new_page(viewport={'width':w,'height':850}); await pg.goto(f'http://127.0.0.1:4101/parts/{s}.html'); await pg.wait_for_timeout(500)
            await pg.evaluate("k=>document.querySelector(`circle.pp-dring[data-key=\"${k}\"]`).dispatchEvent(new MouseEvent('click',{bubbles:true}))",k); await pg.wait_for_timeout(900)
            if s!='ill60': await pg.evaluate("scrollTo(0,document.querySelector('circle.pp-dring').closest('svg').getBoundingClientRect().top+scrollY-90)"); await pg.wait_for_timeout(200)
            await pg.screenshot(path=f'shots/n-{s}.png')
        await b.close()
asyncio.run(main())
