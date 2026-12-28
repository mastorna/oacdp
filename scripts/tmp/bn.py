from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":1200,"height":900})
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://localhost:4101/parts/ill7.html"); pg.wait_for_timeout(800); pg.screenshot(path="/tmp/bn-top.png")
    pg.locator(".pp-table").scroll_into_view_if_needed(); pg.locator(".pp-table").screenshot(path="/tmp/bn-tab.png")
    for u in ["index","search"]: pg.goto(f"http://localhost:4101/parts/{u}.html"); pg.wait_for_timeout(400)
    print(errs); b.close()
