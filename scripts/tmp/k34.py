from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":1200,"height":1000})
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://localhost:4101/parts/ill34.html"); pg.wait_for_timeout(1200)
    for k in ["14","15"]:
        r=pg.locator(f".pp-dring[data-key='{k}']").first; bb=r.bounding_box()
        pg.locator("#pp-dstage").scroll_into_view_if_needed(); bb=r.bounding_box()
        pg.mouse.click(bb['x']+bb['width']/2, bb['y']+bb['height']/2); pg.wait_for_timeout(600)
        print(k, pg.locator("#pp-dchip").inner_text().replace("\n"," | ")[:120], "| row:", pg.evaluate("(document.querySelector('button.pp-row[aria-pressed=true]')||{}).innerText||''").replace("\n"," | ")[:80])
    pg.locator(f".pp-dring[data-key='14']").first.hover(); pg.wait_for_timeout(300)
    print("end markers:", pg.locator(".pp-dend").count())
    pg.locator("#pp-dstage").screenshot(path="/tmp/k34.png")
    pg.goto("http://localhost:4101/parts/index.html"); pg.wait_for_timeout(500); pg.locator(".pp-gnav").screenshot(path="/tmp/gnav.png")
    pg.set_viewport_size({"width":390,"height":844}); pg.wait_for_timeout(300); pg.locator(".pp-gnav").screenshot(path="/tmp/gnav-m.png")
    print("errors",errs); b.close()
