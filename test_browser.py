"""Exercise the five-language local accessibility planning checklist."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
CASES=[("en","en","index.html","index-pt.html"),("pt","pt-BR","index-pt.html","index-es.html"),("es","es","index-es.html","index-fr.html"),("fr","fr","index-fr.html","index-de.html"),("de","de","index-de.html","index.html")]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for k, code, file, next_file in CASES:
        for width in (200,390,1366):
            page=browser.new_page(viewport={"width":width,"height":900})
            errors=[]; remote=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.on("request",lambda req: remote.append(req.url) if req.url.startswith(("http://","https://")) else None)
            page.route("http://**/*",lambda r:r.abort())
            page.route("https://**/*",lambda r:r.abort())
            page.goto((ROOT/file).as_uri())
            assert page.locator("html").get_attribute("lang")==code
            assert page.locator("link[rel=alternate]").count()==6
            assert page.locator(".languages a[aria-current=page]").get_attribute("hreflang")==code
            assert page.locator("a#discovery").get_attribute("href")==f"https://ziontechgroup.com/{k}/discovery/#dq"
            assert page.locator("a#network").get_attribute("href")==f"https://ziontechgroup.com/zion-app-network/directory-{k}.html"
            assert page.locator("select").count()==4
            assert page.locator("label[for]").count()==4
            def counts(): return [page.locator(f"#count-{i}").inner_text() for i in range(3)]
            assert counts()==["4","0","0"]
            page.keyboard.press("Tab")
            assert page.evaluate("document.activeElement.className")=="skip"
            page.keyboard.press("Enter")
            assert page.evaluate("document.activeElement.id")=="review"
            page.keyboard.press("Tab")
            assert page.evaluate("document.activeElement.id")=="check-0"
            page.keyboard.press("ArrowDown")
            assert counts()==["3","1","0"]
            page.locator("#check-1").select_option("2")
            assert counts()==["2","1","1"]
            for i in range(4):page.locator(f"#check-{i}").select_option("2")
            assert counts()==["0","0","4"]
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),(k,width,"overflow")
            page.locator("#reset").focus();page.keyboard.press("Enter")
            page.wait_for_function("document.getElementById('count-0').textContent==='4'")
            assert counts()==["4","0","0"]
            page.locator(f".languages a[href='{next_file}']").click()
            assert Path(unquote(urlsplit(page.url).path)).name==next_file
            assert not errors, errors
            assert not remote, remote
            page.close()
            print(k,width,"PASS")
    browser.close()
print("15 Chromium locale/viewport paths passed")
