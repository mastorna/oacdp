from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg.goto("http://localhost:4101/parts/ill58.html"); pg.wait_for_timeout(1500)
    pg.locator(".pp-stage, [class*=dstage], [class*=stage]").first.scroll_into_view_if_needed(); pg.wait_for_timeout(500)
    pg.screenshot(path="/tmp/s58m.png")
    b.close()
