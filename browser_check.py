from pathlib import Path
from playwright.sync_api import sync_playwright

def run():
    root=Path("results").resolve()
    (root/"screenshots").mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for label,w,h in (("desktop",1440,1000),("mobile",390,844)):
            page=browser.new_page(viewport={"width":w,"height":h},device_scale_factor=1)
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto((root/"workbook.html").as_uri())
            assert page.locator("#detail h2").inner_text().startswith("7.")
            assert page.locator("#detail tbody tr").count()==10
            for scope,count in (("base",19),("mutation",2),("extension",4),("audit",1)):
                page.select_option("#scope",scope)
                assert page.locator("#choices button").count()==count
                assert page.locator("#detail tbody tr").count()>0
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),(label,scope)
                if scope=="audit":
                    assert "59,703" in page.locator(".audit-summary").inner_text()
                    assert page.locator("#detail tbody tr").count()==12
                if scope in ("base","extension","audit"):
                    page.screenshot(path=str(root/"screenshots"/f"{label}-{scope}.jpg"),type="jpeg",quality=80,full_page=True)
            page.select_option("#scope","all")
            page.click('button[data-id="7"]')
            page.click("#next")
            assert page.locator("#detail h2").inner_text().startswith("8.")
            page.click("#prev")
            assert page.locator("#detail h2").inner_text().startswith("7.")
            assert not errors,errors
            page.close()
        browser.close()
if __name__=="__main__":
    run()
