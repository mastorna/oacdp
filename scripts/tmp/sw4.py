from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":1200,"height":1000})
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    for n,page,keys in [("ill7",1,["97","94","5"]),("ill33",1,["41","2"]),("ill38",2,["1"])]:
        pg.goto(f"http://localhost:4101/parts/{n}.html"); pg.wait_for_timeout(1000)
        pg.locator("#pp-dstage").scroll_into_view_if_needed()
        pg.locator(f"[data-dpage='{page}']").click(); pg.wait_for_timeout(300)
        for k in keys:
            rs=pg.locator(f".pp-dring[data-key='{k}']").all()
            vis=[r for r in rs if r.bounding_box() and r.bounding_box()['width']>0 and 0<r.bounding_box()['x']<1200]
            if not vis: print(n,k,"no visible ring"); continue
            bb=vis[-1].bounding_box(); pg.mouse.click(bb['x']+bb['width']/2, bb['y']+bb['height']/2); pg.wait_for_timeout(500)
            sel=pg.evaluate("(document.querySelector('button.pp-row[aria-pressed=true] .pp-keydot')||{}).textContent")
            print(n,"drawing",page+1,"ring",k,"-> row key",sel, [x.get_attribute('aria-pressed') for x in pg.locator('[data-dpage]').all()])
            pg.locator(f"[data-dpage='{page}']").click(); pg.wait_for_timeout(300)
    print("errors",errs); b.close()
