from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":1200,"height":1400})
    pg.goto("http://localhost:4101/parts/ill58.html"); pg.wait_for_timeout(1500); pg.screenshot(path="/tmp/s58.png")
    b.close()
