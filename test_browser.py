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

PILOT_CASES={
  "en": {
    "note": "Fictional AI ticket page: the keyboard review is completed and a screenshot documents that the “Request human review” control cannot be reached with Tab. Choose Needs follow-up for keyboard and focus, even when evidence of the problem exists; record the affected step, the observed behavior, the responsible reviewer and the next retest separately. If the other three areas have evidence recorded, the counts are 0 not reviewed, 1 needs follow-up and 3 evidence recorded. Four evidence-recorded selections do not certify conformance or authorize a pilot.",
    "label": "Review the separate fictional AI pilot checklist",
    "limit": "The separate checklist asks how to request human review. The accessibility observation is not automatically transferred; a qualified human reviewer checks evidence and applicable rules, not this tool.",
    "href": "https://ziontechgroup.com/ai-compliance-auditor/#review",
    "lang": "en"
  },
  "pt": {
    "note": "Página fictícia de chamados com IA: a revisão do teclado foi feita e uma captura documenta que o controle “Solicitar revisão humana” não é alcançável com Tab. Escolha Requer acompanhamento para teclado e foco, mesmo havendo evidência do problema; registre separadamente a etapa afetada, o comportamento observado, o responsável pela revisão e o próximo reteste. Se as outras três áreas têm evidências registradas, os totais são 0 não revisadas, 1 requer acompanhamento e 3 com evidência registrada. Quatro seleções de evidência registrada não certificam conformidade nem autorizam um piloto.",
    "label": "Veja a lista separada de revisão do piloto fictício de IA",
    "limit": "A lista separada pergunta como solicitar revisão humana. A observação de acessibilidade não é transferida automaticamente; um revisor humano qualificado analisa evidências e regras aplicáveis, não esta ferramenta.",
    "href": "https://ziontechgroup.com/ai-compliance-auditor/pt/#review",
    "lang": "pt-BR"
  },
  "es": {
    "note": "Página ficticia de tickets con IA: se completó la revisión con teclado y una captura documenta que no se alcanza el control «Solicitar revisión humana» con Tab. Selecciona Requiere seguimiento para teclado y foco aunque haya evidencia del problema; registra por separado el paso afectado, el comportamiento observado, la persona responsable de la revisión y la próxima comprobación. Si las otras tres áreas tienen evidencia registrada, los recuentos son 0 sin revisar, 1 requiere seguimiento y 3 con evidencia registrada. Cuatro selecciones de evidencia registrada no certifican la conformidad ni autorizan una prueba.",
    "label": "Consulta la lista independiente de revisión de la prueba ficticia de IA",
    "limit": "La lista independiente pregunta cómo solicitar revisión humana. La observación de accesibilidad no se transfiere automáticamente; una persona cualificada revisa la evidencia y las normas aplicables, no esta herramienta.",
    "href": "https://ziontechgroup.com/ai-compliance-auditor/es/#review",
    "lang": "es"
  },
  "fr": {
    "note": "Page fictive de tickets avec IA : la vérification au clavier est terminée et une capture montre que la commande « Demander un examen humain » est inaccessible avec Tab. Choisissez Suivi nécessaire pour le clavier et le focus, même si le problème est documenté ; consignez séparément l’étape touchée, le comportement observé, la personne responsable de la revue et le prochain nouveau test. Si les trois autres domaines ont un élément probant enregistré, les totaux sont 0 non vérifié, 1 suivi nécessaire et 3 éléments probants enregistrés. Quatre sélections d’éléments probants ne certifient pas la conformité et n’autorisent pas un essai.",
    "label": "Consulter la liste de revue distincte de l’essai fictif d’IA",
    "limit": "La liste distincte demande comment solliciter un examen humain. L’observation d’accessibilité n’est pas transférée automatiquement ; une personne qualifiée examine les éléments probants et les règles applicables, pas cet outil.",
    "href": "https://ziontechgroup.com/ai-compliance-auditor/fr/#review",
    "lang": "fr"
  },
  "de": {
    "note": "Fiktive KI-Ticketseite: Die Tastaturprüfung ist abgeschlossen, und ein Bildschirmfoto belegt, dass „Menschliche Prüfung anfordern“ mit Tab nicht erreichbar ist. Wählen Sie für Tastatur und Fokus Nachprüfung erforderlich, auch wenn ein Nachweis des Problems vorliegt; erfassen Sie betroffenen Schritt, beobachtetes Verhalten, Prüfverantwortlichen und nächsten Wiederholungstest separat. Sind für die anderen drei Bereiche Nachweise erfasst, lauten die Summen 0 nicht geprüft, 1 Nachprüfung erforderlich und 3 Nachweise erfasst. Vier erfasste Nachweise bescheinigen keine Konformität und genehmigen keinen Pilotversuch.",
    "label": "Die separate Prüfliste zum fiktiven KI-Pilotversuch ansehen",
    "limit": "Die separate Liste fragt, wie eine menschliche Prüfung angefordert werden kann. Die Beobachtung zur Barrierefreiheit wird nicht automatisch übertragen; ein qualifizierter menschlicher Prüfer beurteilt Nachweise und geltende Regeln, nicht dieses Werkzeug.",
    "href": "https://ziontechgroup.com/ai-compliance-auditor/de/#review",
    "lang": "de"
  }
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
            pilot=PILOT_CASES[k]
            link=page.locator("#ai-pilot-review")
            assert link.get_attribute("href")==pilot["href"]
            assert link.get_attribute("lang")==code
            assert link.get_attribute("hreflang")==code
            assert link.get_attribute("aria-describedby")=="ai-pilot-note"
            assert link.inner_text()==pilot["label"]
            assert page.locator("#follow-up-example").inner_text()==pilot["note"]
            assert page.locator("#ai-pilot-note").inner_text()==pilot["limit"]
            assert page.locator("a").count()==13
            readme=(ROOT/"README.md").read_text(encoding="utf-8")
            assert rfp_url(k) in readme
            assert pilot["href"] in readme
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
            page.locator("#check-0").select_option("1")
            assert counts()==["0","1","3"]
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
    # Separate synthetic AI pilot fixture; original RFP and strict no-network tests unchanged.
    for k, code, file, _ in CASES:
        for width in (200,390,1366):
            page=browser.new_page(viewport={"width":width,"height":900})
            seen=[]
            expected=PILOT_CASES[k]["href"]
            def route_fixture(route):
                req=route.request
                seen.append((req.method,req.url))
                if req.method=="GET" and req.url==expected.split("#")[0]:
                    return route.fulfill(content_type="text/html",body=f'<html lang="{code}"><main id="review" tabindex="-1">Fictional pilot review</main></html>')
                return route.abort()
            page.route("https://**/*",route_fixture)
            page.route("http://**/*",route_fixture)
            page.goto((ROOT/file).as_uri())
            assert [page.locator(f"#check-{i}").input_value() for i in range(4)]==["0"]*4
            page.locator("#rfp-outline").focus()
            page.keyboard.press("Tab")
            assert page.evaluate("document.activeElement.id")=="ai-pilot-review"
            page.keyboard.press("Enter")
            page.wait_for_url(expected)
            assert page.locator("html").get_attribute("lang")==code
            assert page.locator("#review").is_visible()
            assert page.evaluate("document.activeElement.id")=="review"
            assert seen==[("GET",expected.split("#")[0])],seen
            page.go_back()
            assert [page.locator(f"#check-{i}").input_value() for i in range(4)]==["0"]*4
            assert [page.locator(f"#count-{i}").inner_text() for i in range(3)]==["4","0","0"]
            page.close()
    print("15 native AI pilot keyboard fixture paths passed (GET only)")
    browser.close()
print("15 native RFP keyboard fixture paths passed (GET only)")
print("15 Chromium locale/viewport paths passed")
