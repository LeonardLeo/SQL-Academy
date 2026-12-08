"""Verify the live learning interface, progress, query execution and lab behaviour."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

BASE="http://127.0.0.1:8000"
ROOT=Path("results/academy-screenshots")

def run():
    ROOT.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for label,w,h in (("desktop",1440,1000),("mobile",390,844)):
            page=browser.new_page(viewport={"width":w,"height":h},device_scale_factor=1)
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(BASE)
            expect(page.locator("#content h2")).to_have_text("Reading tables")
            assert page.locator("#path [data-module]").count()==28
            page.screenshot(path=str(ROOT/f"{label}-learn.jpg"),type="jpeg",quality=80,full_page=True)
            page.locator('[data-exercise="B1-1"]').click()
            page.locator("#editor").fill("SEL")
            expect(page.locator("#sql-completions")).to_be_visible()
            page.locator("#editor").press("Tab")
            expect(page.locator("#editor")).to_have_value("SELECT")
            page.locator("#editor").fill("SELECT * FROM produc")
            expect(page.locator("#sql-completions")).to_contain_text("products")
            page.locator("#editor").fill("SELECT p.product_id FROM products p WHERE p.list_pr")
            expect(page.locator("#sql-completions")).to_contain_text("list_price_cents")
            page.locator("#editor").press("Tab")
            expect(page.locator("#editor")).to_have_value("SELECT p.product_id FROM products p WHERE p.list_price_cents")
            page.locator("#editor").fill("SELECT product_id, name, list_price_cents FROM products")
            expect(page.locator(".tok-keyword").first).to_have_text("SELECT")
            page.locator("#run").click()
            expect(page.locator("#results")).to_contain_text("80 rows")
            page.locator("#check").click()
            expect(page.locator("#feedback")).to_contain_text("Correct on both")
            expect(page.locator("#progress-label")).to_have_text("1 / 240")
            page.screenshot(path=str(ROOT/f"{label}-practice.jpg"),type="jpeg",quality=80,full_page=True)
            page.locator('[data-exercise="B1-2"]').click()
            page.locator("#editor").fill("SELECT 1")
            page.locator("#check").click()
            expect(page.locator("#feedback")).to_contain_text("requested number of columns")
            page.locator("#hint").click()
            expect(page.locator("#hint-box")).to_contain_text("active=1")
            page.locator("#solution").click()
            expect(page.locator("#solution-box")).to_contain_text("Solution revealed")
            page.locator("#use-solution").click()
            page.locator("#check").click()
            expect(page.locator("#feedback")).to_contain_text("Correct on both")
            expect(page.locator('[data-exercise="B1-2"]')).to_contain_text("Assisted")
            page.locator('[data-mode="labs"]').click()
            assert page.locator("[data-lab]").count()==10
            page.locator("#editor").fill("INSERT INTO items VALUES(4,'Cable',20,900);")
            page.locator("#check").click()
            expect(page.locator("#feedback")).to_contain_text("Lab passed")
            page.screenshot(path=str(ROOT/f"{label}-lab.jpg"),type="jpeg",quality=80,full_page=True)
            page.locator('[data-mode="schema"]').click()
            page.locator('[data-table="order_lines"]').click()
            page.locator("#sample").click()
            expect(page.locator("#results")).to_contain_text("10 rows")
            expect(page.locator("#content")).to_contain_text("product_id")
            assert page.locator(".schema-results").count()==1
            page.screenshot(path=str(ROOT/f"{label}-database.jpg"),type="jpeg",quality=80,full_page=True)
            page.locator('[data-mode="projects"]').click()
            expect(page.locator("#content")).to_contain_text("Catalogue and inventory briefing")
            page.select_option("#project-level","Mastery")
            expect(page.locator("#content")).to_contain_text("Customer lifecycle")
            assert page.locator("[data-project]").count()==5
            page.screenshot(path=str(ROOT/f"{label}-projects.jpg"),type="jpeg",quality=80,full_page=True)
            page.locator('[data-mode="engines"]').click()
            expect(page.locator("#content h2").first).to_have_text("Native SQL environments")
            page.select_option("#native-engine","sqlserver")
            page.locator("#native-solution").click()
            expect(page.locator("#content")).to_contain_text("SELECT TOP (5)")
            page.screenshot(path=str(ROOT/f"{label}-engines.jpg"),type="jpeg",quality=80,full_page=True)
            page.select_option("#native-level","Mastery")
            assert page.locator("[data-native]").count()==5
            page.select_option("#native-engine","postgres")
            page.locator("#native-solution").click()
            expect(page.locator("#content")).to_contain_text("WITH RECURSIVE")
            page.locator('[data-module="M3"]').click()
            expect(page.locator("#content h2")).to_have_text("Complex analytical patterns")
            page.locator('[data-exercise="M3-6"]').click()
            expect(page.locator("#content h2")).to_contain_text("Capstone")
            for tab in ("learn","practice","labs","schema","projects","engines"):
                page.locator(f'[data-mode="{tab}"]').click()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),(label,tab)
            page.reload()
            expect(page.locator("#progress-label")).to_have_text("3 / 240")
            assert not errors,errors
            page.close()
        browser.close()

if __name__=="__main__":
    run()
