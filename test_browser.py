"""Exercise the five-language local accessibility planning checklist."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
CASES=[("en","en","index.html","index-pt.html"),("pt","pt-BR","index-pt.html","index-es.html"),("es","es","index-es.html","index-fr.html"),("fr","fr","index-fr.html","index-de.html"),("de","de","index-de.html","index.html")]
RFP_ROOT="https://ziontechgroup.com/zion-ai-rfp-responder/"
RFP_FILES={"en":"","pt":"index-pt-br.html","es":"index-es.html","fr":"index-fr.html","de":"index-de.html"}
RFP_LABELS={
    "en": "RFP requirement outline (fictional)",
    "pt": "Esboço de requisitos de RFP (fictício)",
    "es": "Esquema de requisitos de RFP (ficticio)",
    "fr": "Trame d’exigences d’appel d’offres (fictive)",
    "de": "Gliederung für Ausschreibungsanforderungen (fiktiv)"
}

def rfp_url(k): return RFP_ROOT + RFP_FILES[k] + "#demo"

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
            rfp=page.locator("#rfp-outline")
            assert rfp.get_attribute("href")==rfp_url(k)
            assert rfp.get_attribute("lang")==code
            assert rfp.get_attribute("hreflang")==code
            assert rfp.inner_text()==RFP_LABELS[k]
            assert page.locator("#rfp-outline-note").is_visible()
            readme=(ROOT/"README.md").read_text(encoding="utf-8")
            assert rfp_url(k) in readme
            assert f"https://ziontechgroup.com/zion-app-network/directory-{k}.html" in readme
            assert "zion-app-network/home-" not in readme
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
    # Separate GET-only navigation fixture; retain the original strict no-network tests.
    for k, code, file, _ in CASES:
        for width in (200,390,1366):
            page=browser.new_page(viewport={"width":width,"height":900})
            seen=[]
            expected=rfp_url(k)
            def route_fixture(route):
                req=route.request
                seen.append((req.method,req.url))
                if req.method=="GET" and req.url==expected.split("#")[0]:
                    return route.fulfill(content_type="text/html",body=f'<html lang="{code}"><main id="demo">Fictional RFP outline</main></html>')
                return route.abort()
            page.route("https://**/*",route_fixture)
            page.route("http://**/*",route_fixture)
            page.goto((ROOT/file).as_uri())
            assert [page.locator(f"#check-{i}").input_value() for i in range(4)]==["0"]*4
            assert [page.locator(f"#count-{i}").inner_text() for i in range(3)]==["4","0","0"]
            page.locator('a[href="https://www.w3.org/WAI/test-evaluate/preliminary/"]').focus()
            page.keyboard.press("Tab")
            assert page.evaluate("document.activeElement.id")=="rfp-outline"
            page.keyboard.press("Enter")
            page.wait_for_url(expected)
            assert page.locator("html").get_attribute("lang")==code
            assert page.locator("#demo").is_visible()
            assert seen==[("GET",expected.split("#")[0])],seen
            page.go_back()
            assert [page.locator(f"#check-{i}").input_value() for i in range(4)]==["0"]*4
            assert [page.locator(f"#count-{i}").inner_text() for i in range(3)]==["4","0","0"]
            page.close()
    browser.close()
print("15 native RFP keyboard fixture paths passed (GET only)")
print("15 Chromium locale/viewport paths passed")
