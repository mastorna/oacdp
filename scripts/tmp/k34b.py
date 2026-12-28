from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":1200,"height":1000})
    pg.goto("http://localhost:4101/parts/ill34.html"); pg.wait_for_timeout(1200)
    print(pg.evaluate("[...document.querySelectorAll('.pp-dring')].filter(r=>['14','15'].includes(r.dataset.key)).map(r=>[r.dataset.key,r.getAttribute('cx'),r.getAttribute('cy'),r.getAttribute('class')])"))
    pg.locator("#pp-dstage").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    r=pg.locator(".pp-dring[data-key='15']").first; bb=r.bounding_box(); print(bb)
    pg.mouse.click(bb['x']+bb['width']/2, bb['y']+bb['height']/2); pg.wait_for_timeout(700)
    print(pg.locator("#pp-dchip").inner_text().replace("\n"," | ")[:80])
    pg.locator("#pp-dstage").screenshot(path="/tmp/k34.png")
    b.close()
