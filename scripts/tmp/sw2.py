from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":1200,"height":1000})
    pg.goto("http://localhost:4101/parts/ill7.html"); pg.wait_for_timeout(1200)
    print(pg.evaluate("""()=>{const t=document.querySelector('#pp-rows, .pp-table, table'); return t? t.outerHTML.slice(0,700):'no table'}"""))
    b.close()
