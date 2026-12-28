from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":1200,"height":1100})
    pg.goto("http://localhost:4101/parts/ill58.html"); pg.wait_for_timeout(1500)
    pg.locator("svg").filter(has=pg.locator(".pp-dring")).first.scroll_into_view_if_needed()
    r=pg.locator(".pp-dring").nth(1); r.click(); pg.wait_for_timeout(600)
    pg.screenshot(path="/tmp/s58b.png")
    pg.goto("http://localhost:4101/parts/index.html"); pg.wait_for_timeout(800)
    el=pg.locator("text=SP Sets").first; el.scroll_into_view_if_needed(); pg.screenshot(path="/tmp/home.png")
    b.close()
