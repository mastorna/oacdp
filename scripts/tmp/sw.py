from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    errs=[]
    for name,vp in [("d",{"width":1200,"height":1000}),("m",{"width":390,"height":844})]:
        pg=b.new_page(viewport=vp); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://localhost:4101/parts/ill7.html"); pg.wait_for_timeout(1200)
        st=pg.locator("#pp-dstage"); st.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        st.screenshot(path=f"/tmp/sw-{name}-1.png")
        print(name, pg.evaluate("document.getElementById('pp-dsvg').getAttribute('viewBox')"))
        if name=="d":
            pg.locator("[data-dpage='1']").click(); pg.wait_for_timeout(400); st.screenshot(path="/tmp/sw-d-2.png")
            print("page2", pg.evaluate("document.getElementById('pp-dsvg').getAttribute('viewBox')"))
            pg.locator("[data-dpage='0']").click(); pg.wait_for_timeout(300)
            # pick key 97 in the list (only on drawing 2?) 
            rows=pg.locator("tr[data-i]") if pg.locator("tr[data-i]").count() else pg.locator(".pp-row")
            print("rows", rows.count())
            # select by JS: find a row whose key cell is 97
            ok=pg.evaluate("""()=>{const r=[...document.querySelectorAll('[data-i]')].find(e=>/^\\s*97\\s*$/.test((e.querySelector('td,.pp-k')||{}).textContent||'')); if(!r) return 'none'; r.click(); return 'clicked'}""")
            pg.wait_for_timeout(900); print("97:", ok, pg.evaluate("document.getElementById('pp-dsvg').getAttribute('viewBox')"), [x.get_attribute('aria-pressed') for x in pg.locator('[data-dpage]').all()])
            st.screenshot(path="/tmp/sw-d-97.png")
    for n in ["ill33","ill38","ill56","illa38","ill58","ill32"]:
        pg=b.new_page(viewport={"width":1200,"height":1000}); pg.on("pageerror", lambda e: errs.append(n+str(e)))
        pg.goto(f"http://localhost:4101/parts/{n}.html"); pg.wait_for_timeout(900)
        print(n, pg.evaluate("document.getElementById('pp-dsvg') && document.getElementById('pp-dsvg').getAttribute('viewBox')"), pg.locator("[data-dpage]").all_inner_texts())
    print("errors", errs)
    b.close()
