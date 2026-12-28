from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg=b.new_page(viewport={"width":1200,"height":1500})
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    for name in ["ill58","ill8","ill5a5b5","ill19","unmatched-1","unmatched-l","unmatched-sp","unmatched-s","index"]:
        pg.goto(f"http://localhost:4101/parts/{name}.html"); pg.wait_for_timeout(1200)
        h=pg.locator("h1").first.inner_text() if pg.locator("h1").count() else ""
        src=pg.locator(".pp-title-src").first.inner_text() if pg.locator(".pp-title-src").count() else ""
        tabs=pg.locator(".pp-tabs button, .pp-pages button").all_inner_texts()[:12]
        notes=pg.locator(".pp-notes").first.inner_text()[:200] if pg.locator(".pp-notes").count() else ""
        print(name,"|",pg.title(),"|",h,"|",src,"|",tabs,"|",notes.replace("\n"," "))
        if name in ("ill58","index"): pg.screenshot(path=f"/tmp/sh-{name}.png", full_page=(name=="index"))
    print("errors", errs)
    b.close()
