from pathlib import Path
import json, hashlib, re, subprocess
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:8765"
ROUTES = ["/", "/consulta/", "/metodologia/", "/dados/", "/comparador/", "/boletim-semanal/", "/perguntas/", "/sobre/", "/contato/", "/privacidade/"]
m = json.loads((ROOT/"release.json").read_text())
payload = (ROOT/m["file"]).read_bytes()
assert hashlib.sha256(payload).hexdigest() == m["sha256"]
rows = json.loads(payload)
assert len(rows) == 7182 and len({r[0] for r in rows}) == 399
for path in ["portal.js", "assets/site-routes.js", "assets/portal-catalogo.js"]:
    subprocess.run(["node", "--check", str(ROOT/path)], check=True)

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(locale="pt-BR", viewport={"width":1440,"height":900}, accept_downloads=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(str(r.status)+" "+r.url) if r.status >= 400 and r.url.startswith(BASE) else None)
    for route in ROUTES:
        response = page.goto(BASE+route, wait_until="networkidle")
        assert response.status == 200, route
        expect(page.locator("main h1")).to_have_count(1)
        expect(page.locator("#assistant-launch")).to_be_visible()
        page.locator("#assistant-launch").click()
        expect(page.locator("#assistant-panel")).to_be_visible()
        expect(page.locator("#assistant-messages")).to_contain_text("Marie")
        page.locator("#assistant-close").click()
        assert not errors, (route, errors)
        print("OK", route, flush=True)
    # Tema padrão acompanha o sistema e só é exibido dentro da navegação.
    page.goto(BASE+"/", wait_until="networkidle")
    expect(page.locator('#theme-menu input[value="system"]')).to_be_checked()
    expect(page.locator(".theme-options")).to_be_hidden()
    page.emulate_media(color_scheme="dark")
    expect(page.locator("html")).to_have_attribute("data-theme", "gray")
    page.emulate_media(color_scheme="light")
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    # Navegação interna: clique normal mantém uma única aba e respeita o histórico.
    page.goto(BASE+"/", wait_until="networkidle")
    for route in ROUTES[1:-1]:
        previous = page.url
        link = page.locator(f'#main-nav a[data-nav-route="{route}"]')
        assert link.get_attribute("target") in (None, "", "_self"), route
        link.click()
        expect(page).to_have_url(BASE+route)
        assert len(context.pages) == 1, ("nova aba", route)
        page.go_back(wait_until="domcontentloaded")
        expect(page).to_have_url(previous)
        assert len(context.pages) == 1
    previous = page.url
    page.locator('#indice a[href="/metodologia/#metodologia-cp"]').click()
    expect(page).to_have_url(BASE+"/metodologia/#metodologia-cp")
    assert len(context.pages) == 1
    page.go_back(wait_until="domcontentloaded")
    expect(page).to_have_url(previous)
    page.locator('footer a[href="/privacidade/#privacidade"]').click()
    expect(page).to_have_url(BASE+"/privacidade/#privacidade")
    assert len(context.pages) == 1
    page.go_back(wait_until="domcontentloaded")
    expect(page).to_have_url(previous)
    print("OK: navegação interna em uma única aba e botão Voltar.", flush=True)
    page.goto(BASE+"/", wait_until="networkidle")
    expect(page.locator("#home-map svg path.map-shape")).to_have_count(399)
    expect(page.locator("#municipio")).to_have_count(0)
    expect(page.locator("#home-bulletin-link")).to_be_visible()
    page.locator('#home-map [data-code="4100103"]').dispatch_event("click")
    expect(page).to_have_url(BASE+"/consulta/?municipio=4100103#resultados")
    expect(page.locator("#municipio")).to_have_value("4100103")
    assert len(context.pages) == 1
    page.go_back(wait_until="domcontentloaded")
    expect(page).to_have_url(BASE+"/")
    page.goto(BASE+"/consulta/", wait_until="networkidle")
    expect(page.locator("#municipio option")).to_have_count(400)
    page.locator("#municipio").select_option("4100103")
    page.locator("#ano-inicial").select_option("2022")
    page.locator("#ano-final").select_option("2023")
    expect(page.locator("#data-load-status")).to_contain_text("Dados verificados")
    expect(page.locator("#dim-plot svg")).to_be_visible()
    expect(page.locator("#annual-table tr")).to_have_count(2)
    expect(page.locator("#export-selection")).to_be_enabled()
    with page.expect_download() as download:
        page.locator("#export-selection").click()
    assert download.value.suggested_filename.endswith(".csv")
    page.locator("#territory-scope").select_option("parana")
    expect(page.locator("#state-results")).to_be_visible()
    expect(page.locator("#pr-plot svg")).to_be_visible()
    page.locator("#theme-menu summary").click()
    page.locator('#theme-menu input[value="black"]').check()
    page.locator("#theme-menu summary").click()
    page.locator("#main-nav a[data-nav-route='/comparador/']").click()
    expect(page.locator("html")).to_have_attribute("data-theme","black")
    page.locator("#compare-a").select_option("4100103")
    page.locator("#compare-b").select_option("4100202")
    page.locator("#compare-year").select_option("2023")
    expect(page.locator("#compare-status")).to_contain_text("Abatiá")
    expect(page.locator("#compare-table tr")).to_have_count(5)
    expect(page.locator("#compare-reading")).to_contain_text("IVEEM agregado")
    page.goto(BASE+"/dados/",wait_until="networkidle")
    expect(page.locator("#release-status")).to_contain_text("Integridade dos dados conferida")
    expect(page.locator("#export-all")).to_be_enabled()
    with page.expect_download() as download:
        page.locator("#export-all").click()
    assert download.value.suggested_filename.endswith(".csv")
    page.goto(BASE+"/?municipio=4100103&inicio=2023&fim=2023#resultados",wait_until="networkidle")
    expect(page).to_have_url(BASE+"/consulta/?municipio=4100103&inicio=2023&fim=2023#resultados")
    expect(page.locator("#municipio")).to_have_value("4100103")
    page.goto(BASE+"/#metodologia-cp",wait_until="networkidle")
    expect(page).to_have_url(re.compile(r"/metodologia/#metodologia-cp$"))
    expect(page.locator("#metodologia-cp")).to_be_visible()
    page.goto(BASE+"/perguntas/",wait_until="networkidle")
    expect(page.locator(".faq-item")).to_have_count(100)
    page.locator("#faq-search").fill("PIB")
    assert page.locator(".faq-item:visible").count() > 0
    assert not errors, errors
    for width in (1101, 1164, 1280, 1366, 1400, 1440, 1920):
        page.set_viewport_size({"width":width,"height":900})
        page.goto(BASE+"/",wait_until="networkidle")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2"), width
        expect(page.locator("#main-nav > a")).to_have_count(10)
        expect(page.locator("#main-nav a[data-nav-route='/consulta/']")).to_be_visible()
        geometry = page.evaluate("""() => {
            const brand=document.querySelector('.header .brand').getBoundingClientRect();
            const theme=document.querySelector('.header .theme-control').getBoundingClientRect();
            const links=[...document.querySelectorAll('.header .nav > a')];
            const boxes=links.map(a=>a.getBoundingClientRect());
            return {
                noOverlap: brand.right <= boxes[0].left && boxes.every((b,i)=>i===0||boxes[i-1].right<=b.left+0.5) && boxes.at(-1).right<=theme.left+0.5,
                leadingGap:boxes[0].left-brand.right,
                font:parseFloat(getComputedStyle(links[0]).fontSize),
                labels:[...document.querySelectorAll('.header .nav-label-full')].every(e=>getComputedStyle(e).display!=='none')
            };
        }""")
        assert geometry["noOverlap"], (width, geometry)
        assert geometry["leadingGap"] <= 32, (width, geometry)
        assert geometry["font"] >= 15, (width, geometry)
        assert geometry["labels"] == (width >= 1600), (width, geometry)
        print("OK: cabeçalho", width, geometry, flush=True)
    page.set_viewport_size({"width":390,"height":844})
    for route in ROUTES:
        page.goto(BASE+route,wait_until="networkidle")
        expect(page.locator("#nav-toggle")).to_be_visible()
        expect(page.locator("#main-nav")).to_be_hidden()
        expect(page.locator(".header .wrap > #theme-menu")).to_be_visible()
        expect(page.locator("#theme-menu .theme-palette")).to_be_visible()
        page.locator("#theme-menu summary").click()
        expect(page.locator(".theme-options")).to_be_visible()
        expect(page.locator('#theme-menu input[value="black"]')).to_be_checked()
        page.keyboard.press("Escape")
        expect(page.locator(".theme-options")).to_be_hidden()
        expect(page.locator("#nav-toggle")).to_have_attribute("aria-expanded", "false")
        page.locator("#nav-toggle").click()
        expect(page.locator("#main-nav")).to_be_visible()
        page.locator("#nav-toggle").click()
        expect(page.locator("#theme-menu")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2"), route
    for width in (320, 360, 390, 768, 1100):
        page.set_viewport_size({"width":width,"height":844})
        page.goto(BASE+"/",wait_until="networkidle")
        expect(page.locator("#theme-menu")).to_be_visible()
        page.locator("#theme-menu summary").click()
        assert page.evaluate("""() => {
            const b=document.querySelector('.brand').getBoundingClientRect(),t=document.querySelector('#theme-menu summary').getBoundingClientRect(),n=document.querySelector('#nav-toggle').getBoundingClientRect(),p=document.querySelector('.theme-options').getBoundingClientRect();
            return b.right<=t.left+0.5 && t.right<=n.left+0.5 && Math.abs(t.top-n.top)<8 && p.left>=0 && p.right<=innerWidth && document.documentElement.scrollWidth<=innerWidth+2;
        }"""), width
        page.locator('#theme-menu input[value="system"]').check()
        expect(page.locator('#theme-menu input[value="system"]')).to_be_checked()
        page.locator('#theme-menu input[value="black"]').check()
        page.keyboard.press("Escape")
    page.set_viewport_size({"width":1440,"height":900})
    expect(page.locator("#main-nav > #theme-menu")).to_be_visible()
    assert not errors, errors
    # Independent English locale: no browser translation API is required.
    intl = browser.new_context(locale="en-GB", viewport={"width":390,"height":844})
    ip = intl.new_page()
    ip.goto(BASE+"/",wait_until="networkidle")
    expect(ip.locator("main h1")).to_have_text("Understand municipal economic vulnerability.")
    expect(ip.locator("#iveem-language-control")).to_be_visible()
    ip.locator("#iveem-language-control summary").click()
    ip.locator("#iveem-language-control select").select_option("pt-PT")
    expect(ip.locator("main h1")).to_have_text("Compreenda a vulnerabilidade económica municipal.")
    european_intro = "O Índice de Vulnerabilidade Económica Estrutural Municipal (IVEEM) foi desenvolvido por Lucas Luft na sua monografia de Ciências Económicas na UEPG, sob orientação da Prof.ª Doutora Augusta Pelinski Raiher, em 2026."
    expect(ip.locator("main .hero .lead")).to_have_text(european_intro)
    # Reproduce a page translator replacing the lead with English after switching.
    ip.locator("main .hero .lead").evaluate("el => {el.textContent = 'The Municipal Structural Economic Vulnerability Index (IVEEM) was developed by Lucas Luft in his undergraduate Economics thesis at UEPG.'}")
    expect(ip.locator("main .hero .lead")).to_have_text(european_intro)
    expect(ip.locator("main .hero .lead")).to_have_attribute("lang","pt-PT")
    expect(ip.locator("main .hero .lead")).to_have_attribute("translate","no")
    ip.locator("#iveem-language-control summary").click()
    ip.locator("#iveem-language-control select").select_option("en-US")
    expect(ip.locator("main h1")).to_have_text("Understand municipal economic vulnerability.")
    ip.goto(BASE+"/metodologia/",wait_until="networkidle")
    expect(ip.locator("main h1")).to_have_text("Methodology.")
    expect(ip.locator("#metodologia-cp")).to_have_text("1. Productive concentration (CP)")
    expect(ip.locator(".formula").first).to_contain_text("HHI")
    ip.locator("#iveem-language-control summary").click()
    ip.locator("#iveem-language-control select").select_option("pt-BR")
    expect(ip.locator("main h1")).to_have_text("Metodologia.")
    # Each supported language displays its native headline without the Translator API.
    expected_headlines = {
        "es": "Comprenda la vulnerabilidad económica municipal.",
        "fr": "Comprendre la vulnérabilité économique municipale.",
        "zh": "了解市镇经济脆弱性。",
        "hi": "नगरपालिका की आर्थिक संवेदनशीलता को समझें।",
        "ar": "افهم الهشاشة الاقتصادية للبلديات.",
        "bn": "পৌরসভার অর্থনৈতিক ভঙ্গুরতা বুঝুন।",
        "id": "Pahami kerentanan ekonomi munisipalitas.",
        "ur": "بلدیات کی معاشی کمزوری کو سمجھیں۔",
    }
    ip.goto(BASE+"/",wait_until="networkidle")
    expect(ip.locator("#iveem-language-control select option")).to_have_count(13)
    for locale, headline in expected_headlines.items():
        ip.locator("#iveem-language-control summary").click()
        ip.locator("#iveem-language-control select").select_option(locale)
        expect(ip.locator("main h1")).to_have_text(headline)
        expect(ip.locator("#iveem-language-note")).to_be_visible()
        assert ip.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2"), locale
    # Native Marie answers known translated FAQ questions without a browser translator.
    for locale, question, expected in (
        ("en-US", "What does IVEEM stand for?", "Municipal Structural Economic Vulnerability Index"),
        ("es", "¿Cómo se calcula el IVEEM?", "25%"),
        ("fr", "L’IVEEM prévoit-il les crises économiques ?", "Non."),
        ("zh", "IVEEM如何计算？", "25%"),
        ("ar", "كيف يُحسب مؤشر IVEEM؟", "25%"),
        ("en-GB", "How is IVEEM calculated?", "25%"),
        ("pt-PT", "O que é valor acrescentado?", "valor que uma atividade acrescenta"),
        ("hi", "IVEEM की गणना कैसे की जाती है?", "25%"),
        ("bn", "IVEEM কীভাবে গণনা করা হয়?", "25%"),
        ("id", "Bagaimana IVEEM dihitung?", "25%"),
        ("ur", "IVEEM کا حساب کیسے لگایا جاتا ہے؟", "25%"),
    ):
        ip.locator("#iveem-language-control summary").click()
        ip.locator("#iveem-language-control select").select_option(locale)
        ip.goto(BASE+"/perguntas/",wait_until="networkidle")
        # Every FAQ question and primary answer must have a non-empty native entry.
        faq_stats = ip.evaluate("""locale => {
          const original = new DOMParser().parseFromString(window.IVEEM_FAQ_HTML, "text/html");
          const items = Array.from(original.querySelectorAll(".faq-item"));
          const en = locale.startsWith("en-");
          const get = s => en ? window.IVEEM_NATIVE_I18N[s]?.[0] : locale === "pt-PT" ? window.IVEEM_NATIVE_I18N[s]?.[1] : window.IVEEM_NATIVE_EXTRA[s]?.[locale];
          return {count:items.length, missing:items.filter(el => !get(el.querySelector("summary").textContent.trim()) || !get(el.querySelector("p").textContent.trim())).length};
        }""",locale)
        assert faq_stats == {"count":100,"missing":0}, (locale,faq_stats)
        ip.locator("#assistant-launch").click()
        ip.locator("#assistant-input").fill(question)
        ip.locator("#assistant-input").press("Enter")
        reply = ip.locator("#assistant-messages .bot").last
        expect(reply).not_to_have_attribute("aria-busy","true",timeout=12000)
        expect(reply).to_contain_text(expected)
        ip.locator("#assistant-close").click()
    # Verify native specialized knowledge and a follow-up in every locale, with no Translator API.
    ml = browser.new_context(locale="en-US")
    ml.add_init_script("Object.defineProperty(window, 'Translator', {value: undefined, configurable: true});")
    mp = ml.new_page()
    mp.goto(BASE+"/",wait_until="networkidle")
    for locale in ["pt-PT","en-US","en-GB","es","fr","zh","hi","ar","bn","id","ur"]:
        mp.locator("#iveem-language-control summary").click()
        mp.locator("#iveem-language-control select").select_option(locale)
        record = mp.evaluate("l => window.IVEEM_MARIE_MATCHER.record('M082',l)",locale)
        copy = mp.evaluate("l => window.IVEEM_MARIE_MATCHER.copy(l)",locale)
        mp.locator("#assistant-launch").click()
        mp.locator("#assistant-reset").click()
        mp.locator("#assistant-input").fill(record["q"])
        mp.locator("#assistant-input").press("Enter")
        answer = mp.locator("#assistant-messages .bot").last
        expect(answer).not_to_have_attribute("aria-busy","true",timeout=12000)
        expect(answer.locator("p")).to_have_text(record["a"])
        mp.locator("#assistant-input").fill(copy["debate"][0])
        mp.locator("#assistant-input").press("Enter")
        answer = mp.locator("#assistant-messages .bot").last
        expect(answer).not_to_have_attribute("aria-busy","true",timeout=12000)
        expect(answer.locator("p")).to_have_text(record["objection"])
        defense = mp.evaluate("l => window.IVEEM_MARIE_MATCHER.record('B01',l)",locale)
        mp.locator("#assistant-input").fill(defense["q"])
        mp.locator("#assistant-input").press("Enter")
        answer = mp.locator("#assistant-messages .bot").last
        expect(answer).not_to_have_attribute("aria-busy","true",timeout=12000)
        expect(answer).to_contain_text(defense["a"])
        expect(answer).to_contain_text(defense["source"])
        mp.locator("#assistant-close").click()
    ml.close()
    # Simulate supported and unsupported browser translation APIs without downloading models.
    hybrid = browser.new_context(locale="en-US")
    hybrid.add_init_script("""window.Translator = {
      availability: async () => 'available',
      create: async () => ({translate: async s => 'LOCAL: ' + s, destroy() {}})
    };""")
    hp = hybrid.new_page()
    hp.goto(BASE+"/",wait_until="networkidle")
    expect(hp.locator("main h1")).to_have_text("Understand municipal economic vulnerability.")
    hp.wait_for_function("window.IVEEM_LANGUAGE.capability === 'active'")
    hp.locator("main").evaluate("el => { const p=document.createElement('p'); p.id='hybrid-test'; p.textContent='Trecho de teste ainda sem catálogo.'; el.append(p); }")
    expect(hp.locator("#hybrid-test")).to_have_text("LOCAL: Trecho de teste ainda sem catálogo.")
    expect(hp.locator("main h1")).to_have_text("Understand municipal economic vulnerability.")
    hp.locator("#iveem-language-control summary").click()
    hp.locator("#iveem-language-control select").select_option("pt-BR")
    expect(hp.locator("#hybrid-test")).to_have_text("Trecho de teste ainda sem catálogo.")
    hybrid.close()
    # A language switch must not start a model download during navigation.
    optional = browser.new_context(locale="pt-BR")
    optional.add_init_script("""window.createdModels = 0;
      Object.defineProperty(window, "Translator", {value: {
        availability: async () => "downloadable",
        create: async () => {window.createdModels++; return {translate:async s=>s,destroy(){}};}
      }, configurable:true});""")
    tp = optional.new_page()
    tp.goto(BASE+"/perguntas/",wait_until="networkidle")
    tp.locator("#iveem-language-control summary").click()
    tp.locator("#iveem-language-control select").select_option("es")
    tp.wait_for_function("window.IVEEM_LANGUAGE.capability === 'downloadable'")
    assert tp.evaluate("window.createdModels") == 0
    tp.reload(wait_until="networkidle")
    tp.wait_for_function("window.IVEEM_LANGUAGE.capability === 'downloadable'")
    assert tp.evaluate("window.createdModels") == 0
    tp.locator("#iveem-language-control summary").click()
    tp.locator("#iveem-language-control button").click()
    tp.wait_for_function("window.IVEEM_LANGUAGE.capability === 'active'")
    assert tp.evaluate("window.createdModels") == 1
    optional.close()
    noapi = browser.new_context(locale="en-US")
    noapi.add_init_script("Object.defineProperty(window, 'Translator', {value: undefined, configurable: true});")
    np = noapi.new_page()
    np.goto(BASE+"/",wait_until="networkidle")
    np.wait_for_function("window.IVEEM_LANGUAGE.capability === 'unavailable'")
    expect(np.locator("main h1")).to_have_text("Understand municipal economic vulnerability.")
    noapi.close()
    intl.close()
    browser.close()
print("OK: integridade, sintaxe, 10 rotas, Marie, mapa, gráficos, comparador, CSV, FAQ, tema e navegação móvel.")
