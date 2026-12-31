import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:4101/parts/'
P=['bt25','bt25a']+[f'bt{n}' for n in [*range(1,10),16,17,20,21,*range(26,40)]]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w,h in((1280,900),(390,844)):
            c=await b.new_context(viewport={'width':w,'height':h},has_touch=w<500); pg=await c.new_page()
            errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); 
            for s in P:
                await pg.goto(B+s+'.html'); await pg.wait_for_load_state('load'); await pg.wait_for_timeout(400)
                r=await pg.evaluate("""async()=>{
                  const rings=[...document.querySelectorAll('circle.pp-dring')]; let ok=0,bad=[];
                  for(const c of rings){ c.dispatchEvent(new MouseEvent('click',{bubbles:true})); await new Promise(r=>setTimeout(r,15));
                    const on=[...document.querySelectorAll('.pp-row.pp-on')]; const k=c.dataset.key;
                    const kt=document.getElementById('pp-part-k'); const t=kt?kt.textContent:'';
                    if(on.length&&(t.startsWith('Key '+k+' ')||t==='Key '+k)) ok++; else bad.push(k+':'+on.length+':'+t);}
                  return {rings:rings.length,norow:document.querySelectorAll('circle.pp-dring-norow').length,ok,bad:bad.slice(0,5),rows:document.querySelectorAll('.pp-row').length,wide:document.documentElement.scrollWidth-innerWidth,notes:[...document.querySelectorAll('.pp-notes p')].map(e=>e.textContent),h:document.title}}""")
                print(w,s,r)
                await pg.reload(); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/home/claude/work/shots/{s}-{w}.png')
            print('errors',errs)
        await b.close()
asyncio.run(main())
