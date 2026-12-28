from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for name,vp in [("d",{"width":1200,"height":1100}),("m",{"width":390,"height":844})]:
        pg=b.new_page(viewport=vp)
        pg.goto("http://localhost:4101/parts/ill7.html"); pg.wait_for_timeout(1500)
        st=pg.locator(".pp-dstage, .pp-stage").first; st.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        st.screenshot(path=f"/tmp/s7{name}.png")
        print(name, pg.evaluate("""()=>{const s=document.querySelector('.pp-dstage svg,.pp-stage svg'); if(!s) return null; const v=s.getAttribute('viewBox'); const g=[...s.querySelectorAll('[transform]')].slice(0,6).map(e=>e.tagName+':'+e.getAttribute('transform')); return {v, w:s.clientWidth,h:s.clientHeight,g, imgs:[...s.querySelectorAll('image')].map(i=>[i.getAttribute('href'),i.getAttribute('width'),i.getAttribute('height'),i.getAttribute('x'),i.getAttribute('y'),i.getAttribute('transform')])}}"""))
    b.close()
