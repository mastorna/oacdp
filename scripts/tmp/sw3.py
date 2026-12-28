from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":1200,"height":1000})
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://localhost:4101/parts/ill7.html"); pg.wait_for_timeout(1200)
    vb=lambda: pg.evaluate("document.getElementById('pp-dsvg').getAttribute('viewBox')")
    pr=lambda: [x.get_attribute('aria-pressed') for x in pg.locator('[data-dpage]').all()]
    for k in ["93","5","97","93"]:
        r=pg.locator("button.pp-row").filter(has=pg.locator(".pp-keydot", has_text=__import__("re").compile("^"+k+"$"))).first
        txt=r.inner_text().replace("\n"," | ")[:60]; r.click(); pg.wait_for_timeout(900)
        print(k, txt, vb(), pr(), pg.evaluate("document.getElementById('pp-dcam').style.transform"))
    pg.locator("#pp-dstage").screenshot(path="/tmp/sw-97.png")
    # page tab -> scan of drawing 2
    t=pg.locator("a.pp-tab[data-pdf='106']")
    if t.count(): t.first.click(); pg.wait_for_timeout(500); print("tab106", vb(), pr(), pg.locator("#pp-stage-cap").inner_text()[:90])
    print("errors", errs)
    b.close()
