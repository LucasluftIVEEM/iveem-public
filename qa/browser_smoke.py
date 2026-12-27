"""Teste funcional em navegador real. Execute a partir da raiz do repositório.
Instale playwright==1.57.0 e execute python -m playwright install chromium.
Sem BASE_URL, usa servidor HTTP local; BASE_URL=https://iveem.com.br/ verifica produção.
"""
import csv
import hashlib
import io
import json
import os
import re
import threading
from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "release.json").read_text())
raw = (ROOT / manifest["file"]).read_bytes()
assert hashlib.sha256(raw).hexdigest() == manifest["sha256"]
municipal_catalog = json.loads((ROOT / "assets" / "municipal-links.json").read_text(encoding="utf-8"))
municipal_urls = municipal_catalog["urls"]
assert len(municipal_urls) == len(set(municipal_urls.values())) == 399
assert all(re.fullmatch(r"https://[a-z0-9.-]+\.(?:pr\.gov\.br|atende\.net)/(?:cidadao/?)?", url) for url in municipal_urls.values())

rows = json.loads(raw)
assert len(rows) == len({(r[0], r[1]) for r in rows}) == 7182
assert Counter(r[1] for r in rows) == {y: 399 for y in range(2006, 2024)}
assert {(r[0], r[1]) for r in rows if r[6] is None} == {
    ("4107553", 2008), ("4117255", 2008), ("4118501", 2008)
}
for code, year, cp, ff, bsof, dext, iveem, flags in rows:
    for value in (cp, ff, bsof, dext, iveem):
        assert value is None or 0 <= value <= 1
    if iveem is not None:
        assert abs(iveem - (cp + ff + bsof + dext) / 4) <= 1e-10
    else:
        assert cp is bsof is dext is None and ff is not None
lookup = {(r[0], r[1]): r for r in rows}
base = os.environ.get("BASE_URL", "").strip()
label = "production" if base else "local"
server = None
if not base:
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
base = base.rstrip("/") + "/"
errors = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(locale="pt-BR", viewport={"width": 1440, "height": 900}, accept_downloads=True)
        page.on("pageerror", lambda error: errors.append(str(error)))
        response = page.goto(base, wait_until="domcontentloaded")
        assert response and response.ok
        # SEO metadata must accurately describe the public release.
        expect(page).to_have_title("IVEEM Paraná | Vulnerabilidade Econômica Estrutural Municipal")
        expect(page.locator('head link[rel="canonical"]')).to_have_attribute("href", "https://iveem.com.br/")
        expect(page.locator('head meta[name="robots"]')).to_have_attribute("content", "index,follow")
        expect(page.locator('head link[rel="icon"]')).to_have_attribute("href", "/assets/favicon.png")
        expect(page.locator('head link[rel="shortcut icon"]')).to_have_attribute("href", "/favicon.ico")
        fallback = page.request.get(urljoin(base, "favicon.ico"))
        assert fallback.ok and fallback.body()[:8] == bytes([0, 0, 1, 0, 1, 0, 96, 96])
        icon = page.request.get(urljoin(base, "assets/favicon.png"))
        assert fallback.body()[22:] == icon.body(), "Os ícones ICO e PNG devem representar a mesma marca"
        assert icon.ok and icon.body()[:8] == b"\x89PNG\r\n\x1a\n"
        assert int.from_bytes(icon.body()[16:20], "big") == int.from_bytes(icon.body()[20:24], "big") == 96
        expect(page.locator('head meta[name="description"]')).to_have_attribute("content", re.compile("399 municípios do Paraná"))
        graph = json.loads(page.locator('head script[type="application/ld+json"]').text_content())["@graph"]
        entities = {node["@type"]: node for node in graph}
        assert set(entities) == {"WebSite", "WebPage", "Person", "Dataset"}
        assert entities["WebSite"]["name"] == "IVEEM Paraná"
        assert entities["Person"]["name"] == "Lucas Luft"
        dataset = entities["Dataset"]
        assert dataset["version"] == manifest["version"]
        assert dataset["temporalCoverage"] == "2006/2023"
        assert dataset["distribution"][0]["contentUrl"] == "https://iveem.com.br/" + manifest["file"]
        assert dataset["license"] == "https://iveem.com.br/licenca-dados-v1.html"
        page.goto(urljoin(base, "dados/"))
        expect(page.locator('#dados a[href="/licenca-dados-v1.html"]')).to_be_visible()
        terms = page.request.get(urljoin(base, "licenca-dados-v1.html"))
        assert terms.ok and "Não é uma licença aberta geral" in terms.text()
        assert "ODbL" in terms.text() and manifest["version"] in terms.text()
        expect(page.locator('#dados a[href="https://github.com/LucasluftIVEEM/iveem-public"]')).to_be_visible()
        expect(page.locator("#release-status")).to_contain_text("Integridade dos dados conferida")
        expect(page.locator("#release-status")).not_to_contain_text(manifest["version"])
        page.goto(urljoin(base, "privacidade/"))
        expect(page.locator("#privacidade")).to_contain_text("Não solicitamos dados pessoais nem pagamentos")
        expect(page.locator("#privacidade")).to_contain_text("endereços IP")
        expect(page.locator("#prevencao-golpes")).to_contain_text("Não faça pagamentos em nome do IVEEM")
        expect(page.locator("#prevencao-golpes")).to_contain_text("Mecanismo Especial de Devolução")
        expect(page.locator("#prevencao-golpes")).to_contain_text("não é garantida")
        expect(page.locator("#prevencao-golpes")).to_contain_text("BC PROTEGE+")
        expect(page.locator('#prevencao-golpes a[href="https://www.gov.br/pt-br/servicos/proteger-se-com-o-bc-protege"]')).to_have_attribute("target", "_blank")
        expect(page.locator('#prevencao-golpes a[href="https://www.bcb.gov.br/meubc/relatoriocontasrelacionamentos/"]')).to_be_visible()
        expect(page.locator("#prevencao-golpes")).to_contain_text("não impede todos os tipos de fraude")
        expect(page.locator('#prevencao-golpes a[href="https://www.policiacivil.pr.gov.br/servicos/Servicos/BOs/Registrar-Boletim-de-Ocorrencia-de-estelionato-JGoMW930"]')).to_have_attribute("target", "_blank")
        expect(page.locator('#prevencao-golpes a[href="https://www.instagram.com/lucas.luft_/"]')).to_be_visible()
        page.goto(urljoin(base, "dados/"))
        expect(page.locator("#citation-text")).to_contain_text("LUFT, Lucas.")
        expect(page.locator("#citation-text")).not_to_contain_text(manifest["version"])
        expect(page.locator("#citation-text")).not_to_contain_text("Ponta Grossa")
        expected_access = page.evaluate('new Intl.DateTimeFormat("pt-BR",{day:"numeric",month:"short",year:"numeric"}).format(new Date())')
        expect(page.locator("#citation-text")).to_contain_text("Acesso em: " + expected_access)
        # Verifica que uma página mantida aberta atualiza a data local, sem fixar a data de publicação.
        next_access = page.evaluate("""() => {
            const RealDate = window.Date;
            const tomorrow = new RealDate();
            tomorrow.setDate(tomorrow.getDate()+1);
            window.Date = class extends RealDate {
                constructor(...args){ super(...(args.length ? args : [tomorrow.getTime()])); }
            };
            window.__restoreCitationDate = () => { window.Date = RealDate; };
            window.dispatchEvent(new Event("focus"));
            return new Intl.DateTimeFormat("pt-BR",{day:"numeric",month:"short",year:"numeric"}).format(new Date());
        }""")
        assert next_access != expected_access
        expect(page.locator("#citation-text")).to_contain_text("Acesso em: " + next_access)
        page.evaluate('window.__restoreCitationDate(); window.dispatchEvent(new Event("focus"));')
        expect(page.locator("#citation-text")).to_contain_text("Acesso em: " + expected_access)
        page.goto(urljoin(base, "consulta/"))
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        expect(page.locator("#data-load-status")).not_to_contain_text(manifest["version"])
        expect(page.locator("#export-report")).to_be_disabled()
        page.goto(urljoin(base, "perguntas/"))
        # FAQ: pesquisa sempre visível e lista recolhida por padrão.
        faq_list = page.locator("#faq-list")
        expect(page.locator("#faq-search")).to_be_visible()
        expect(page.locator("#faq-category")).to_be_visible()
        expect(faq_list).not_to_have_attribute("open", "")
        expect(page.locator(".faq-item")).to_have_count(100)
        expect(page.locator(".faq-item:visible")).to_have_count(0)
        faq_list.locator(":scope > summary").click()
        expect(faq_list).to_have_attribute("open", "")
        expect(page.locator(".faq-item:visible")).to_have_count(100)
        faq_list.locator(":scope > summary").click()
        expect(faq_list).not_to_have_attribute("open", "")
        page.locator("#faq-search").fill("inflação")
        expect(faq_list).to_have_attribute("open", "")
        assert 0 < page.locator(".faq-item:visible").count() < 100
        page.locator("#faq-search").fill("zzzz123semresultado")
        expect(page.locator("#faq-empty")).to_be_visible()
        page.locator("#faq-search").fill("")
        expect(faq_list).not_to_have_attribute("open", "")
        page.locator("#faq-category").select_option("Conceitos básicos")
        expect(faq_list).to_have_attribute("open", "")
        expect(page.locator('.faq-group[data-faq-group="Conceitos básicos"]')).to_be_visible()
        expect(page.locator(".faq-group:visible")).to_have_count(1)
        page.locator("#faq-category").select_option("")
        expect(faq_list).not_to_have_attribute("open", "")
        page.goto(urljoin(base, "consulta/"))
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        expect(page.locator("#municipio")).to_have_value("")
        expect(page.locator("#municipality-links")).to_be_hidden()
        expect(page.locator("#ano-inicial")).to_have_value("")
        expect(page.locator("#ano-final")).to_have_value("")
        expect(page.locator("#export-selection")).to_be_disabled()
        expect(page.locator("#share-selection")).to_be_disabled()
        assert page.evaluate("""() => {
            const ids = ['municipio-busca', 'municipio', 'ano-inicial', 'ano-final', 'full-period', 'clear-selection', 'consulta-status', 'export-selection', 'share-selection'];
            return ids.slice(1).every((id, i) =>
                Boolean(document.getElementById(ids[i]).compareDocumentPosition(document.getElementById(id)) & Node.DOCUMENT_POSITION_FOLLOWING));
        }"""), "As ações de exportação e compartilhamento devem vir depois dos filtros"

        expect(page.locator("#selection-alert")).to_be_hidden()
        expect(page.locator("#result-map .map-shape")).to_have_count(399, timeout=30000)
        expect(page.locator('#main-nav a[href="#publicacoes"]')).to_have_count(0)
        expect(page.locator('#main-nav a[href="#resultados"]')).to_have_count(0)
        expect(page.locator('#main-nav a[href="/consulta/"]')).to_be_visible()
        expect(page.locator("#resultados")).to_have_count(1)
        expect(page.locator("#publicacoes")).to_have_count(0)
        expect(page.locator(".brand-map")).to_be_visible()
        assert page.locator(".brand-map").evaluate("(img) => img.complete && img.naturalWidth > 0"), "Silhueta do Paraná indisponível"
        expect(page.locator(".brand")).to_have_attribute("href", "/")
        expect(page.locator(".brand-wordmark")).to_contain_text("IVEEM")
        page.goto(urljoin(base, "sobre/"))
        expect(page.locator('#sobre a[href="https://orcid.org/0009-0008-7414-8733"]')).to_be_visible()
        for lattes_id, name in (("2807884379340559", "Augusta Pelinski Raiher"), ("5752597965903671", "William Sales de Melo"), ("1614751196185869", "Alysson Luiz Stege")):
            link = page.locator('#sobre .academic-committee a[href="https://busca-cv-lattes.cnpq.br/curriculo/' + lattes_id + '"]')
            expect(link).to_be_visible()
            expect(link).to_have_attribute("target", "_blank")
            expect(link).to_have_attribute("rel", "noopener noreferrer")
            expect(link.locator("..")).to_contain_text(name)

        page.goto(urljoin(base, "contato/"))
        expect(page.locator('#main-nav a[href="/contato/"]')).to_have_count(1)
        expect(page.locator('#contato a[href="mailto:iveem.lucasluft@gmail.com"]')).to_have_count(1)
        email_card = page.locator('#contato .item').filter(has=page.locator('a[href="mailto:iveem.lucasluft@gmail.com"]'))
        expect(email_card).to_contain_text("Canal principal de contato")
        expect(email_card).to_contain_text("parcerias")
        expect(email_card).to_contain_text("prefeituras")
        expect(email_card).to_contain_text("assim que possível")
        for url in ("https://www.linkedin.com/in/lucasluft01", "https://www.instagram.com/lucas.luft_/", "https://busca-cv-lattes.cnpq.br/curriculo/4641673322979102"):
            link = page.locator('#contato a[href="' + url + '"]')
            expect(link).to_be_visible()
            expect(link).to_have_attribute("target", "_blank")
            expect(link).to_have_attribute("rel", "noopener noreferrer")


        page.goto(urljoin(base, "consulta/"))
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        assert page.evaluate("""() => {
            const ids = ['dim-plot', 'annual-table', 'aggregate-plot', 'leitura-municipal', 'temporal-comparison-panel'];
            return ids.slice(1).every((id, i) =>
                Boolean(document.getElementById(ids[i]).compareDocumentPosition(document.getElementById(id)) & Node.DOCUMENT_POSITION_FOLLOWING));
        }"""), "Os gráficos e tabelas devem preceder a interpretação"

        page.goto(base)
        expect(page.locator("#home-map .map-shape")).to_have_count(399, timeout=30000)
        colors = page.locator("#home-map .map-shape").evaluate_all("(paths) => Array.from(new Set(paths.map(p => getComputedStyle(p).fill)))")
        assert colors == ["rgb(21, 93, 151)"], colors
        expect(page.locator(".map-caption")).to_contain_text("cobertura territorial")
        expect(page.locator("#indice .dimension-link")).to_have_count(4)
        for key in ("cp", "ff", "bsof", "dext"):
            target = "#metodologia-" + key
            link = page.locator('#indice .dimension-link[href="/metodologia/' + target + '"]')
            expect(link).to_be_visible()
            link.focus()
            page.keyboard.press("Enter")
            expect(page.locator(target)).to_be_focused()
            assert page.url.endswith(target), page.url
            panel = page.locator(target).locator("..")
            expect(panel).to_contain_text("O que mede e por que importa?")
            expect(panel).to_contain_text("Exemplo didático (dados hipotéticos)")
            expect(panel.locator(".scientific-alert")).to_be_visible()
            panel.locator('.method-back a[href="/#indice"]').click()
            assert page.url.endswith("#indice"), page.url
        expect(page.locator("#dim-plot svg")).to_have_count(0)
        expect(page.locator("#aggregate-plot svg")).to_have_count(0)
        expect(page.locator("#result-map .map-shape.selected")).to_have_count(0)
        path = page.locator('#home-map [data-code="4119905"]')
        path.dispatch_event("pointerenter")
        expect(page.locator("#home-map-hover")).to_contain_text("Ponta Grossa")
        expect(page.locator("#municipio")).to_have_count(0)
        path.dispatch_event("click")
        expect(page).to_have_url(re.compile(r"/consulta/\?municipio=4119905#resultados$"))
        expect(page.locator("#municipio")).to_have_value("4119905")
        expect(page.locator("#municipality-links")).to_be_visible()
        expect(page.locator("#municipal-website")).to_have_attribute("href", municipal_urls["4119905"], timeout=20000)
        expect(page.locator("#municipal-website")).to_contain_text("Ponta Grossa")
        expect(page.locator("#municipal-website")).to_have_attribute("target", "_blank")
        expect(page.locator("#municipal-ibge")).to_have_attribute("href", "https://www.ibge.gov.br/cidades-e-estados/pr/ponta-grossa.html")
        expect(page.locator("#ano-inicial")).to_be_focused()
        expect(page.locator("#dim-plot svg")).to_have_count(0)
        page.locator("#ano-inicial").select_option("2015")
        page.locator("#ano-final").select_option("2017")
        expect(page.locator("#annual-table tr")).to_have_count(3)
        expect(page.locator("#dim-plot svg")).to_be_visible()
        expect(page.locator("#aggregate-plot svg")).to_be_visible()
        page.locator('#result-map [data-code="4106902"]').dispatch_event("pointerenter")
        expect(page.locator("#result-map-hover")).to_contain_text("Curitiba")
        expect(page.locator("#municipio")).to_have_value("4119905")
        page.locator('#result-map [data-code="4106902"]').dispatch_event("click")
        expect(page.locator("#municipio")).to_have_value("4106902")
        expect(page.locator("#municipal-website")).to_have_attribute("href", municipal_urls["4106902"])
        expect(page.locator("#municipal-ibge")).to_contain_text("Curitiba")
        expect(page.locator("#ano-inicial")).to_have_value("2015")
        expect(page.locator("#ano-final")).to_have_value("2017")
        page.locator("#clear-selection").click()
        expect(page.locator("#municipio")).to_have_value("")
        expect(page.locator("#municipality-links")).to_be_hidden()
        expect(page.locator("#ano-inicial")).to_have_value("")
        expect(page.locator("#ano-final")).to_have_value("")
        expect(page.locator("#selection-alert")).to_be_hidden()
        search = page.locator("#municipio-busca")
        search.fill("Pato")
        expect(page.locator("#municipio-sugestoes")).to_be_visible()
        expect(page.locator("#municipio-sugestoes [role=option]")).to_have_count(2)
        expect(page.locator("#municipio-sugestao-4118451")).to_contain_text("Pato Bragado")
        expect(page.locator("#municipio-sugestoes [role=option]").nth(1)).to_contain_text("Pato Branco")
        expect(page.locator("#municipio")).to_have_value("")
        search.press("ArrowDown")
        expect(search).to_have_attribute("aria-activedescendant", "municipio-sugestao-4118451")
        search.press("Enter")
        expect(page.locator("#municipio")).to_have_value("4118451")
        expect(search).to_have_value("Pato Bragado")
        expect(page.locator("#municipio-sugestoes")).to_be_hidden()
        search.fill("sao jose dos pinhais")
        expect(page.locator("#municipio-sugestao-4125506")).to_contain_text("São José dos Pinhais")
        search.press("Escape")
        expect(page.locator("#municipio-sugestoes")).to_be_hidden()
        search.fill("4119905")
        expect(page.locator("#municipio-sugestoes [role=option]")).to_have_count(1)
        page.locator("#municipio-sugestao-4119905").click()
        expect(page.locator("#municipio")).to_have_value("4119905")
        expect(search).to_have_value("Ponta Grossa")
        expect(page.locator("#municipio-sugestoes")).to_be_hidden()
        expect(page.locator("#dim-plot svg")).to_have_count(0)
        page.locator("#full-period").click()
        expect(page.locator("#annual-table tr")).to_have_count(18)
        expect(page.locator("#municipio")).to_have_value("4119905")
        expect(page.locator("#result-map .map-shape.selected")).to_have_count(1)
        expect(page.locator("#result-map .map-shape.selected")).to_have_attribute("data-code", "4119905")
        expect(page.locator("#focus-summary > div")).to_have_count(5)
        expect(page.locator("#period-reading")).to_be_visible()
        expect(page.locator("#period-summary > div")).to_have_count(5)
        expect(page.locator("#annual-reading-details")).not_to_have_attribute("open", "")
        expect(page.locator("#focus-summary")).to_be_hidden()
        expect(page.locator("#period-summary [data-dimension=iveem]")).to_contain_text("18 de 18 anos")
        page.locator("#annual-reading-toggle").click()
        expect(page.locator("#focus-summary")).to_be_visible()
        page.locator("#annual-reading-toggle").click()
        expect(page.locator("#focus-summary")).to_be_hidden()
        expect(page.locator("#temporal-comparison")).not_to_have_attribute("open", "")
        expect(page.locator("#temporal-results")).to_be_hidden()
        page.locator("#municipio-busca").fill("")
        page.locator("#municipio").select_option("4118451")
        expect(page.locator("#period-summary [data-dimension=iveem]")).to_contain_text("2006–2023")
        expect(page.locator("#quick-verdict")).to_be_visible()
        expect(page.locator("#consulta-status")).not_to_contain_text(manifest["version"])
        expect(page.locator("#export-report")).to_be_enabled()
        for fmt in ("svg", "png"):
            with page.expect_download() as chart_download:
                page.locator('#download-chart-dim-plot button[data-format="'+fmt+'"]').click()
            raw_chart = chart_download.value.path().read_bytes()
            assert chart_download.value.suggested_filename.endswith("."+fmt)
            if fmt == "svg":
                assert b"IVEEM Paran" in raw_chart and b"2023" in raw_chart and b"chart-year-hit" not in raw_chart
            else:
                assert raw_chart.startswith(b"\x89PNG\r\n\x1a\n")
        with page.expect_popup() as report_popup:
            page.locator("#export-report").click()
        report = report_popup.value
        expect(report.locator("#iveem-report h1")).to_contain_text("Pato Bragado")
        expect(report.locator("#iveem-report table tbody tr")).to_have_count(18)
        expect(report.locator("#iveem-report figure > svg")).to_have_count(2)
        assert report.pdf(format="A4").startswith(b"%PDF")
        report.close()
        expect(page.locator("#dimension-selection-note")).to_be_hidden()
        expect(page.locator("#full-scale-option")).to_be_hidden()
        expect(page.locator("#dim-plot svg")).to_have_attribute("data-scale-min", "0")
        expect(page.locator("#dim-plot svg")).to_have_attribute("data-scale-max", "1")
        # As legendas exibem só as siglas; o nome por extenso permanece acessível.
        assert page.locator("#municipal-results .series .series-option").all_text_contents() == ["CP", "FF", "BSOF", "DEXT"]
        assert page.locator("#state-results .series .series-option").all_text_contents() == ["CP", "FF", "BSOF", "DEXT", "IVEEM"]
        expect(page.locator('input[data-dim="cp"]')).to_have_attribute("aria-label", "CP — Concentração produtiva")
        for key in ("cp", "ff", "bsof", "dext"):
            line = page.locator('#dim-plot path[data-series="' + key + '"]')
            swatch = page.locator('#municipal-results .series-option[data-indicator="' + key + '"] .series-swatch line')
            assert line.evaluate("(el) => getComputedStyle(el).strokeWidth") == "4px"
            assert line.evaluate("(el) => getComputedStyle(el).stroke") == swatch.evaluate("(el) => getComputedStyle(el).stroke")
            assert line.get_attribute("stroke-dasharray") == swatch.get_attribute("stroke-dasharray")
        assert len(set(page.locator('#dim-plot path[data-series]').evaluate_all("(els) => els.map(e=>e.getAttribute('stroke-dasharray'))"))) == 4
        expect(page.locator('#aggregate-plot path[data-series="iveem"]')).to_have_attribute("stroke-width", "5")
        # Todos os anos do intervalo aparecem; cursor usa coordenadas do SVG e o valor original.
        plot = page.locator("#dim-plot")
        assert plot.locator(".chart-year-label").all_text_contents() == [str(y) for y in range(2006, 2024)]
        assert page.locator("#aggregate-plot .chart-year-label").all_text_contents() == [str(y) for y in range(2006, 2024)]
        graph = plot.locator("svg")
        graph.scroll_into_view_if_needed()
        for year in (2006, 2014, 2022, 2023):
            pos = graph.evaluate("""(g, year) => {
                const label = g.querySelector('.chart-year-label[data-year="'+year+'"]');
                const hit = g.querySelector('.chart-year-hit');
                const p = new DOMPoint(Number(label.getAttribute('x')), Number(hit.getAttribute('y'))+30).matrixTransform(g.getScreenCTM());
                return {x:p.x,y:p.y};
            }""", year)
            page.mouse.move(pos["x"], pos["y"])
            expect(plot.locator(".chart-year-tooltip")).to_have_attribute("data-year", str(year))
            expect(plot.locator(".chart-year-title")).to_have_text(str(year))
            assert plot.locator(".chart-year-value").count() == 4
            assert plot.locator(".chart-year-guide").get_attribute("x1") == plot.locator('.chart-year-label[data-year="'+str(year)+'"]').get_attribute("x")
            expect(plot.locator('.chart-year-label.active')).to_have_text(str(year))
        graph.focus()
        graph.press("End")
        expect(plot.locator(".chart-year-tooltip")).to_have_attribute("data-year", "2023")
        graph.press("ArrowLeft")
        expect(plot.locator(".chart-year-tooltip")).to_have_attribute("data-year", "2022")
        graph.press("Home")
        expect(plot.locator(".chart-year-tooltip")).to_have_attribute("data-year", "2006")
        graph.press("Escape")
        expect(plot.locator(".chart-year-tooltip")).to_be_hidden()
        # Glossário local: hover, teclado, toque/clique e sem salto de página.
        expect(page.locator("#glossario-rapido")).to_have_count(0)
        expect(page.locator(".abbr-hint")).to_be_visible()
        expect(page.locator(".abbr-hint")).to_contain_text("sem sair da consulta")
        term = page.locator('#municipal-results .series .abbr-help[data-term="CP"]')
        tooltip = page.locator("#abbr-tooltip")
        term.hover()
        expect(tooltip).to_be_visible()
        expect(tooltip).to_contain_text("Concentração produtiva")
        expect(tooltip).to_contain_text("vínculos formais")
        term.focus()
        page.keyboard.press("Escape")
        expect(tooltip).to_be_hidden()
        term.press("Enter")
        expect(tooltip).to_be_visible()
        current_url = page.url
        page.keyboard.press("Escape")
        expect(tooltip).to_be_hidden()
        assert page.url == current_url
        expect(page.locator('input[data-dim="cp"]')).to_be_checked()
        expect(page.locator('#annual-table').locator('xpath=../thead//th').filter(has_text="CP").locator('.abbr-help')).to_have_count(1)
        term.click()
        expect(tooltip).to_be_visible()
        term.click()
        expect(tooltip).to_be_hidden()
        expect(page.locator('input[data-dim="cp"]')).to_be_checked()
        assert page.evaluate("""() => {
            const verdict = document.getElementById('quick-verdict');
            const before = id => Boolean(document.getElementById(id).compareDocumentPosition(verdict) & Node.DOCUMENT_POSITION_FOLLOWING);
            return ['dim-plot','annual-table','aggregate-plot','aggregate-table','pr-plot','pr-table'].every(before)
                && Boolean(verdict.compareDocumentPosition(document.getElementById('policy-suggestions')) & Node.DOCUMENT_POSITION_FOLLOWING);
        }"""), "Síntese deve vir depois dos gráficos e tabelas, antes das possibilidades de ação"
        expect(page.locator("#quick-verdict .quick-headline")).to_contain_text("melhora no IVEEM")
        expect(page.locator("#quick-verdict .quick-headline")).to_have_attribute("data-direction", "improved")
        expect(page.locator('#quick-verdict [data-indicator="dext"]')).to_have_attribute("data-direction", "worsened")
        expect(page.locator('#quick-verdict [data-indicator="ff"]')).to_have_attribute("data-direction", "improved")
        expect(page.locator("#policy-suggestions")).to_be_visible()
        expect(page.locator("#policy-heading")).to_contain_text("Pato Bragado")
        expect(page.locator("#policy-cards .policy-card")).to_have_count(4)
        expect(page.locator('#policy-cards [data-policy-dimension="ff"]')).to_contain_text("acima da mediana estadual")
        expect(page.locator('#policy-cards [data-policy-dimension="dext"]')).to_contain_text("escore aumentou")
        expect(page.locator('#policy-cards [data-policy-dimension="ff"]')).to_contain_text("sem pressupor aumento de alíquotas")
        expect(page.locator('#policy-cards [data-policy-dimension="dext"]')).to_contain_text("sem desestimular exportações")
        expect(page.locator('#policy-cards [data-policy-dimension="ff"] a')).to_have_attribute("target", "_blank")

        for i, key in enumerate(("cp", "ff", "bsof", "dext", "iveem"), start=2):
            values = [lookup[("4118451", y)][i] for y in range(2006, 2024)]
            shown = page.locator("#period-summary [data-dimension=" + key + "] strong").inner_text()
            assert abs(float(shown.replace(",", ".")) - sum(values)/len(values)) < 0.000100001
        page.locator("#municipio").select_option("4107553")
        page.locator("#ano-inicial").select_option("2008")
        page.locator("#ano-final").select_option("2009")
        expect(page.locator("#period-summary [data-dimension=iveem]")).to_contain_text("1 de 2 anos")
        expect(page.locator("#quick-verdict .quick-headline")).to_have_attribute("data-direction", "unknown")
        expect(page.locator('#quick-verdict [data-indicator="iveem"]')).to_contain_text("Comparação indisponível")
        expect(page.locator("#policy-suggestions")).to_be_visible()

        expect(page.locator("#period-summary [data-dimension=iveem]")).to_contain_text("pelo menos uma das pontas não tem escore")
        expect(page.locator("#period-summary [data-dimension=ff]")).to_contain_text("2 de 2 anos")
        page.locator("#municipio").select_option("4118451")
        page.locator("#ano-final").select_option("2023")
        page.locator("#ano-inicial").select_option("2023")
        page.locator("#ano-final").select_option("2023")
        expect(page.locator("#focal-year")).to_have_value("2023")
        expect(page.locator("#focal-year-field")).to_be_hidden()
        expect(page.locator("#period-reading")).to_be_hidden()
        expect(page.locator("#focus-summary")).to_be_visible()
        expect(page.locator("#annual-table tr")).to_have_count(1)
        expect(page.locator("#focus-summary [data-dimension=cp]")).to_contain_text("0,0786")
        expect(page.locator("#quick-verdict .quick-headline")).to_contain_text("Um único ano")
        expect(page.locator('#quick-verdict [data-indicator="cp"]')).to_contain_text("Abaixo da mediana estadual")

        expect(page.locator("#focus-summary [data-dimension=cp]")).to_contain_text("HHI implícito")
        expect(page.locator("#focus-summary [data-dimension=cp]")).to_contain_text("mediana")
        expect(page.locator("#focus-summary [data-dimension=ff]")).to_contain_text("autonomia tributária implícita")
        expect(page.locator("#focus-summary [data-dimension=bsof]")).to_contain_text("participação implícita")
        expect(page.locator("#focus-summary [data-dimension=iveem]")).to_contain_text("Não é probabilidade de crise")
        # A escolha de subíndices controla a consulta inteira, não os escores.
        page.locator('input[data-dim="ff"]').uncheck()
        page.locator('input[data-dim="bsof"]').uncheck()
        expect(page.locator("#full-scale-option")).to_be_visible()
        expect(page.locator("#all-dimensions-panel")).to_be_hidden()
        expect(page.locator("#aggregate-panel")).to_be_hidden()
        expect(page.locator("#focus-summary > div")).to_have_count(2)
        expect(page.locator("#focus-summary [data-dimension=cp]")).to_be_visible()
        expect(page.locator("#focus-summary [data-dimension=dext]")).to_be_visible()
        expect(page.locator("#focus-summary [data-dimension=ff]")).to_have_count(0)
        expect(page.locator("#focus-summary [data-dimension=iveem]")).to_have_count(0)
        expect(page.locator("#detail-ff").locator("..")).to_be_hidden()
        expect(page.locator("#dim-plot svg")).to_have_attribute("data-chart-type", "bar")
        expect(page.locator("#dim-plot rect[data-series]")).to_have_count(2)
        assert float(page.locator("#dim-plot svg").get_attribute("data-scale-min")) == 0
        hi = float(page.locator("#dim-plot svg").get_attribute("data-scale-max"))
        assert 0.1206144306005476 <= hi <= 0.2
        page.locator("#full-scale").check()
        expect(page.locator("#dim-plot svg")).to_have_attribute("data-scale-max", "1")
        page.locator("#full-scale").uncheck()
        page.locator("#selected-table-details summary").click()
        expect(page.locator("#selected-table-head th")).to_have_count(3)
        assert page.locator("#selected-table-head th").all_text_contents() == ["Ano", "CP", "DEXT"]
        expect(page.locator("#selected-table-body tr")).to_have_count(1)
        aggregate_help = page.locator('#aggregate-option .abbr-help[data-term="IVEEM agregado"]')
        aggregate_help.hover()
        expect(page.locator("#abbr-tooltip")).to_contain_text("Agregado significa reunir várias informações")
        expect(page.locator("#abbr-tooltip")).to_contain_text("25%")
        expect(page.locator("#abbr-tooltip")).to_contain_text("dividimos por quatro")
        aggregate_help.click()
        expect(page.locator("#include-aggregate")).not_to_be_checked()
        page.keyboard.press("Escape")
        expect(page.locator("#abbr-tooltip")).to_be_hidden()
        page.locator("#include-aggregate").check()
        expect(page.locator("#dim-plot rect[data-series]")).to_have_count(3)
        expect(page.locator('#dim-plot rect[data-series="iveem"]')).to_have_count(1)
        assert page.locator("#selected-table-head th").all_text_contents() == ["Ano", "CP", "DEXT", "IVEEM"]
        expect(page.locator("#aggregate-panel")).to_be_visible()
        expect(page.locator("#focus-summary > div")).to_have_count(3)
        expect(page.locator("#focus-summary [data-dimension=iveem] strong")).to_have_text("0,4997")
        page.locator("#include-aggregate").uncheck()
        expect(page.locator('#dim-plot rect[data-series="iveem"]')).to_have_count(0)
        page.locator("#ano-inicial").select_option("2006")
        page.locator("#include-aggregate").check()
        expect(page.locator('#dim-plot path[data-series="iveem"]')).to_have_count(1)
        page.locator("#include-aggregate").uncheck()
        expect(page.locator('#dim-plot path[data-series="iveem"]')).to_have_count(0)
        expect(page.locator("#period-summary > div")).to_have_count(2)
        expect(page.locator("#quick-verdict .quick-headline")).to_contain_text("Resultado misto")
        expect(page.locator("#quick-verdict [data-indicator]")).to_have_count(2)
        expect(page.locator('#quick-verdict [data-indicator="iveem"]')).to_have_count(0)
        expect(page.locator("#policy-cards .policy-card")).to_have_count(2)
        expect(page.locator('#policy-cards [data-policy-dimension="ff"]')).to_have_count(0)
        expect(page.locator('#policy-cards [data-policy-dimension="cp"]')).to_be_visible()
        expect(page.locator('#policy-cards [data-policy-dimension="dext"]')).to_be_visible()

        expect(page.locator("#dim-plot svg")).to_have_attribute("data-chart-type", "line")
        expect(page.locator("#dim-plot path[data-series]")).to_have_count(2)
        expect(page.locator("#selection-alert")).not_to_contain_text("rubricas contábeis")
        expect(page.locator("#selection-alert")).not_to_contain_text("classificação fiscal")
        expect(page.locator("#selection-alert")).to_contain_text("RAIS/eSocial")
        page.locator("#temporal-comparison summary").click()
        page.locator("#sector-a").select_option("2006")
        page.locator("#sector-b").select_option("2023")
        expect(page.locator("#year-compare-table tr")).to_have_count(2)
        assert page.locator("#year-compare-table tr th").all_text_contents() == ["CP", "DEXT"]
        page.locator("#temporal-comparison summary").click()

        page.locator('input[data-dim="cp"]').uncheck()
        page.locator('input[data-dim="dext"]').uncheck()
        expect(page.locator("#dimension-selection-note")).to_be_visible()
        expect(page.locator("#dimension-selection-note")).to_contain_text("Nenhum indicador selecionado")
        expect(page.locator("#leitura-municipal")).to_be_hidden()
        expect(page.locator("#temporal-comparison-panel")).to_be_hidden()
        expect(page.locator("#dim-plot svg")).to_have_count(0)
        page.locator('input[data-dim="cp"]').check()
        expect(page.locator("#dimension-selection-note")).to_be_hidden()
        page.locator('input[data-dim="ff"]').check()
        page.locator('input[data-dim="bsof"]').check()
        page.locator('input[data-dim="dext"]').check()
        expect(page.locator("#full-scale-option")).to_be_hidden()
        expect(page.locator("#dim-plot svg")).to_have_attribute("data-scale-min", "0")
        expect(page.locator("#dim-plot svg")).to_have_attribute("data-scale-max", "1")
        page.locator("#ano-inicial").select_option("2023")
        expect(page.locator("#all-dimensions-panel")).to_be_visible()
        expect(page.locator("#aggregate-panel")).to_be_visible()
        expect(page.locator("#focus-summary > div")).to_have_count(5)

        expect(page.locator("#sector-a")).to_have_value("")
        expect(page.locator("#sector-b")).to_have_value("")
        expect(page.locator("#temporal-results")).to_be_hidden()
        expect(page.locator("#year-compare-table tr")).to_have_count(0)
        page.locator("#temporal-comparison summary").click()
        page.locator("#sector-a").select_option("2006")
        expect(page.locator("#temporal-results")).to_be_hidden()
        page.locator("#sector-b").select_option("2023")
        expect(page.locator("#temporal-results")).to_be_visible()
        expect(page.locator("#year-compare-table tr")).to_have_count(5)
        expect(page.locator("#temporal-reading")).to_contain_text("O que mudou entre os anos?")
        expect(page.locator("#annual-table tr")).to_have_count(1)
        page.locator("#sector-b").select_option("2006")
        expect(page.locator("#temporal-results")).to_be_hidden()
        page.locator("#municipio").select_option("4119905")
        page.locator("#full-period").click()
        expect(page.locator("#temporal-results")).to_be_hidden()
        expect(page.locator("#sector-a")).to_have_value("")
        expect(page.locator("#annual-table tr")).to_have_count(18)

        # Valores exibidos com truncamento; dados CSV mantêm precisão.
        with page.expect_download() as d:
            page.locator("#export-selection").click()
        with d.value.path().open(encoding="utf-8-sig", newline="") as fp:
            selected = list(csv.DictReader(fp, delimiter=";"))
        assert len(selected) == 18
        assert {r["codigo_ibge_7d"] for r in selected} == {"4119905"}
        for r in selected:
            assert abs(float(r["iveem"].replace(",", ".")) - lookup[("4119905", int(r["ano"]))][6]) < 1e-14
        page.goto(urljoin(base, "dados/"))
        expect(page.locator("#release-status")).to_contain_text("Integridade dos dados conferida", timeout=45000)
        with page.expect_download() as d:
            page.locator("#export-all").click()
        with d.value.path().open(encoding="utf-8-sig", newline="") as fp:
            full = list(csv.DictReader(fp, delimiter=";"))
        assert len(full) == 7182
        assert sum(not r["iveem"] for r in full) == 3
        page.goto(urljoin(base, "comparador/"))
        page.locator("#compare-a").select_option("4119905")
        page.locator("#compare-b").select_option("4106902")
        expect(page.locator("#compare-table tr")).to_have_count(5)
        expect(page.locator("#compare-status")).to_contain_text("Ponta Grossa")
        expect(page.locator("#compare-reading .compare-dimension")).to_have_count(4)
        expect(page.locator("#compare-reading .compare-summary")).to_contain_text("IVEEM agregado")
        expect(page.locator("#compare-reading [data-dimension=ff]")).to_contain_text("autonomia tributária")
        expect(page.locator("#compare-reading [data-dimension=dext]")).to_contain_text("VAF")
        expect(page.locator("#compare-reading [data-dimension=ff]")).to_contain_text("Autonomia tributária implícita")
        expect(page.locator("#compare-reading [data-dimension=bsof]")).to_contain_text("Participação implícita")
        expect(page.locator("#compare-reading [data-dimension=cp]")).to_contain_text("HHI implícito")
        expect(page.locator("#compare-reading [data-dimension=dext]")).to_contain_text("não equivale à porcentagem")
        page.locator("#compare-reading").scroll_into_view_if_needed()
        page.screenshot(path=str(ROOT / "qa" / f"{label}-comparador.png"), full_page=False)
        expect(page.locator("#compare-reading .comparison-contribution")).to_have_count(4)
        for i, key in enumerate(("cp", "ff", "bsof", "dext"), start=2):
            a = lookup[("4119905", 2023)][i]
            b = lookup[("4106902", 2023)][i]
            cell = page.locator("#compare-reading [data-dimension=" + key + "] .comparison-contribution").inner_text()
            import math
            value = float(re.search(r"(-?\d+,\d{4}) ponto", cell).group(1).replace(",", "."))
            assert abs(value - math.trunc((b-a)/4*10000)/10000) < 1e-12
        page.locator("#compare-a").select_option("4107553")
        page.locator("#compare-year").select_option("2008")
        expect(page.locator("#compare-reading .compare-summary")).to_contain_text("IVEEM agregado indisponível")
        expect(page.locator("#compare-reading [data-dimension=cp]")).to_contain_text("Ausência não equivale a zero")
        expect(page.locator("#compare-reading .comparison-contribution")).to_have_count(0)
        expect(page.locator("#compare-alert")).to_contain_text("CNAE incompleta")
        page.locator("#compare-b").select_option("4107553")
        expect(page.locator("#compare-reading")).to_contain_text("Selecione dois municípios distintos")
        page.goto(urljoin(base, "?municipio=4107553&inicio=2008&fim=2008#resultados"))
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        expect(page.locator("#municipio")).to_have_value("4107553")
        expect(page.locator("#selection-alert")).to_contain_text("CNAE incompleta")
        expect(page.locator("#aggregate-table tr")).to_have_count(1)
        expect(page.locator("#aggregate-table tr td").first).to_have_text("—")
        page.locator("#ano-inicial").select_option("2010")
        error = page.locator("#period-error")
        expect(error).to_be_visible()
        expect(error).to_contain_text("Período inválido")
        expect(error).to_contain_text("O ano inicial não pode ser maior que o ano final")
        expect(page.locator("#ano-inicial")).to_have_attribute("aria-invalid", "true")
        expect(page.locator("#ano-final")).to_have_attribute("aria-invalid", "true")
        expect(page.locator("#consulta-status")).to_be_hidden()
        expect(page.locator("#export-selection")).to_be_disabled()
        expect(page.locator("#share-selection")).to_be_disabled()
        assert error.evaluate("(e) => getComputedStyle(e).backgroundColor") == "rgb(255, 240, 240)"
        page.locator("#ano-final").select_option("2010")
        expect(error).to_be_hidden()
        expect(page.locator("#ano-inicial")).to_have_attribute("aria-invalid", "false")
        expect(page.locator("#ano-final")).to_have_attribute("aria-invalid", "false")
        expect(page.locator("#consulta-status")).to_be_visible()
        expect(page.locator("#export-selection")).to_be_enabled()
        expect(page.locator("#share-selection")).to_be_enabled()
        page.locator("#municipio-busca").fill("inexistente123")
        expect(page.locator("#municipio")).to_be_disabled()
        # Falha de integridade simulada sobre o navegador real.
        page.route("**/data/iveem.json", lambda route: route.fulfill(status=200, content_type="application/json", body="[]"))
        page.goto(urljoin(base, "consulta/"))
        expect(page.locator("#data-retry")).to_be_visible(timeout=45000)
        expect(page.locator("#export-selection")).to_be_disabled()
        page.goto(urljoin(base, "dados/"))
        expect(page.locator("#release-status")).to_contain_text("falha de integridade", timeout=45000)
        expect(page.locator("#export-all")).to_be_disabled()
        page.goto(urljoin(base, "consulta/"))
        expect(page.locator("#data-retry")).to_be_visible(timeout=45000)
        page.unroute("**/data/iveem.json")
        page.locator("#data-retry").click()
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        # Themes must persist without changing the scientific selection.
        page.goto(base + "?municipio=4118451&inicio=2023&fim=2023#resultados")
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        expect(page.locator("#focus-summary [data-dimension=iveem] strong")).to_have_text("0,4997")
        for theme, color, series_color in [("gray", "rgb(32, 36, 42)", "rgb(107, 182, 255)"), ("black", "rgb(0, 0, 0)", "rgb(107, 182, 255)"), ("light", "rgb(255, 255, 255)", "rgb(0, 87, 184)")]:
            page.locator("#theme-menu summary").click()
            page.locator(f'#theme-menu input[value="{theme}"]').check()
            page.locator("#theme-menu summary").click()
            expect(page.locator("html")).to_have_attribute("data-theme", theme)
            assert page.locator("body").evaluate("(el) => getComputedStyle(el).backgroundColor") == color
            assert page.locator('#dim-plot rect[data-series="cp"]').evaluate("(el) => getComputedStyle(el).fill") == series_color
            expect(page.locator("#focus-summary [data-dimension=iveem] strong")).to_have_text("0,4997")
            expect(page.locator("#municipio")).to_have_value("4118451")
            page.reload()
            expect(page.locator(f'#theme-menu input[value="{theme}"]')).to_be_checked()
            expect(page.locator("html")).to_have_attribute("data-theme", theme)
            expect(page.locator("#focus-summary [data-dimension=iveem] strong")).to_have_text("0,4997", timeout=45000)
            page.goto(base)
            expect(page.locator("#home-map .map-shape")).to_have_count(399, timeout=30000)
            page.screenshot(path=str(ROOT / "qa" / f"{label}-theme-{theme}.png"), full_page=False)
            page.goto(base + "?municipio=4118451&inicio=2023&fim=2023#resultados")
            expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        page.locator("#theme-menu summary").click()
        page.locator('#theme-menu input[value="system"]').check()
        page.locator("#theme-menu summary").click()
        page.emulate_media(color_scheme="dark")
        expect(page.locator("html")).to_have_attribute("data-theme", "gray")
        page.emulate_media(color_scheme="light")
        expect(page.locator("html")).to_have_attribute("data-theme", "light")
        # Statewide descriptive statistics, not an index constructed from statewide inputs.
        page.goto(urljoin(base, "consulta/"))
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        page.locator("#territory-scope").select_option("parana")
        expect(page.locator("#municipal-results")).to_be_hidden()
        expect(page.locator("#municipal-city-field")).to_be_hidden()
        expect(page.locator("#state-results")).to_be_visible()
        expect(page.locator("#export-selection")).to_be_disabled()
        page.locator("#ano-inicial").select_option("2008")
        page.locator("#ano-final").select_option("2008")
        expect(page.locator("#pr-plot svg")).to_have_attribute("data-chart-type", "bar")
        expect(page.locator("#pr-table tr")).to_have_count(5)
        expect(page.locator('#pr-summary [data-pr-dimension="iveem"]')).to_contain_text("396 de 399")
        expect(page.locator('#pr-summary [data-pr-dimension="ff"]')).to_contain_text("399 de 399")
        expect(page.locator("#selection-alert")).to_contain_text("396 municípios")
        for key, i in (("cp", 2), ("ff", 3), ("bsof", 4), ("dext", 5), ("iveem", 6)):
            vals = [r[i] for r in rows if r[1] == 2008 and r[i] is not None]
            shown = page.locator('#pr-summary [data-pr-dimension="' + key + '"] strong').inner_text()
            assert abs(float(shown.replace(",", ".")) - sum(vals)/len(vals)) < 0.000100001
        page.locator("#full-period").click()
        expect(page.locator("#pr-plot svg")).to_have_attribute("data-chart-type", "line")
        expect(page.locator("#pr-table tr")).to_have_count(90)
        expect(page.locator('#pr-summary [data-pr-dimension="iveem"] strong')).to_have_text("0,5572")
        expect(page.locator("#quick-verdict .quick-headline")).to_contain_text("vulnerabilidade média dos municípios")
        expect(page.locator("#quick-verdict-note")).to_contain_text("médias municipais não ponderadas")
        expect(page.locator("#policy-heading")).to_contain_text("municípios do Paraná")
        expect(page.locator("#policy-cards .policy-card")).to_have_count(4)
        expect(page.locator("#policy-priority")).to_contain_text("média municipal aumentou")

        expect(page.locator('#pr-summary [data-pr-dimension="iveem"]')).to_contain_text("7.179 de 7.182")
        for key in ("ff", "bsof", "iveem"):
            page.locator('input[data-pr-dim="' + key + '"]').uncheck()
        expect(page.locator("#pr-summary > div")).to_have_count(2)
        expect(page.locator("#pr-table tr")).to_have_count(36)
        expect(page.locator("#pr-plot path[data-series]")).to_have_count(2)
        with page.expect_download() as download:
            page.locator("#export-selection").click()
        with download.value.path().open(encoding="utf-8-sig", newline="") as fp:
            pr_csv = list(csv.DictReader(fp, delimiter=";"))
        assert len(pr_csv) == 90
        assert next(r for r in pr_csv if r["ano"] == "2008" and r["indicador"] == "IVEEM")["municipios_disponiveis"] == "396"
        page.goto(base + "?escopo=parana&inicio=2023&fim=2023&prdim=cp,dext&prescala=completa#resultados")
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        expect(page.locator("#territory-scope")).to_have_value("parana")
        expect(page.locator("#pr-plot svg")).to_have_attribute("data-scale-max", "1")
        expect(page.locator("#pr-summary > div")).to_have_count(2)
        page.locator("#territory-scope").select_option("municipio")
        page.locator("#municipio").select_option("4118451")
        expect(page.locator("#territory-scope")).to_have_value("municipio")
        expect(page.locator("#municipio")).to_have_value("4118451")
        expect(page.locator("#ano-inicial")).to_have_value("2023")
        expect(page.locator("#state-results")).to_be_hidden()
        expect(page.locator("#focus-summary [data-dimension=iveem] strong")).to_have_text("0,4997")
        # Free, deterministic assistant: public data, FAQ, fallback, privacy and keyboard.
        page.goto(base + "?municipio=4118451&inicio=2023&fim=2023#resultados")
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        page.locator("#assistant-launch").click()
        expect(page.locator("#assistant-input")).to_be_focused()
        expect(page.locator("#assistant-panel [data-assistant-prompt]")).to_have_count(0)
        expect(page.locator('label[for="assistant-input"]')).to_have_count(0)
        expect(page.get_by_role("textbox", name="Sua pergunta", exact=True)).to_have_attribute("placeholder", "Escreva sua pergunta aqui")
        expect(page.locator("#assistant-panel")).to_be_visible()
        expect(page.locator("#assistant-disclaimer")).to_be_visible()
        expect(page.locator("#assistant-privacy")).to_have_attribute("aria-expanded", "true")
        expect(page.locator('#assistant-panel a[href="/contato/#contato"]')).to_have_count(0)
        expect(page.locator("#assistant-launch span")).to_have_text("Assistente")
        expect(page.locator("#assistant-launch img")).to_have_attribute("width", "32")
        expect(page.locator("#assistant-launch img")).to_have_attribute("height", "32")
        expect(page.locator("#assistant-title")).to_contain_text("Marie")
        expect(page.locator("#assistant-messages .bot").first).to_contain_text("Sou Marie")
        expect(page.locator("#assistant-panel .assistant-header img")).to_have_attribute("src", "/assets/marie.svg")
        assert page.locator("#assistant-panel .assistant-header img").evaluate("(img) => img.complete && img.naturalWidth > 0"), "Avatar Marie indisponível"

        requests = []
        def capture_assistant_request(request):
            requests.append(request.url)
        page.on("request", capture_assistant_request)
        def ask(question):
            page.locator("#assistant-input").fill(question)
            page.locator("#assistant-input").press("Enter")
            reply = page.locator("#assistant-messages .bot").last
            # Exercise the skip control for long replies. Other checks wait for the animation.
            if question != "Por que Lucas criou o IVEEM?" and reply.get_attribute("aria-busy") == "true":
                reply.evaluate("""el => el.querySelector(".assistant-choices button")?.click()""")
            expect(reply).not_to_have_attribute("aria-busy", "true", timeout=12000)
            return reply
        # Horário simulado, sem depender do fuso ou da hora do executor.
        page.evaluate("""() => {
            const RealDate = window.Date;
            window.__setMarieClock = (h, m=0) => {
                const stamp = new RealDate(2026, 11, 23, h, m).getTime();
                window.Date = class extends RealDate {
                    constructor(...args){ super(...(args.length ? args : [stamp])); }
                };
            };
            window.__restoreMarieClock = () => { window.Date = RealDate; };
        }""")
        try:
            for hour, question, greeting in ((8, "Bom dia!", "Bom dia!"), (14, "boa tarde", "Boa tarde!"), (21, "Boa noite, Marie!", "Boa noite!"), (9, "Oi", "Oi!"), (9, "Olá", "Olá!"), (1, "Boa madrugada!", "Boa madrugada!")):
                page.evaluate("(h) => window.__setMarieClock(h)", hour)
                response = ask(question)
                expect(response).to_contain_text(greeting)
                expect(response).to_contain_text("Qual é a sua dúvida?")
            page.evaluate("window.__setMarieClock(1,55)")
            expect(ask("boa tarde?")).to_contain_text("Boa madrugada!")
            expect(page.locator("#assistant-messages .bot").last).to_contain_text("01:55")
            expect(ask("Que horas são?")).to_contain_text("01:55")
            expect(ask("Que dia é hoje?")).to_contain_text("23 de dezembro de 2026")
            expect(ask("Boa tarde, Pato Bragado em 2023, por favor")).to_contain_text("0,4997")
        finally:
            page.evaluate("window.__restoreMarieClock()")
        page.locator("#assistant-reset").click()
        expect(ask("Olá!")).to_contain_text("Olá!")
        # The privacy preview stays visible for 10 seconds independently of typing.
        expect(page.locator("#assistant-disclaimer")).to_be_hidden(timeout=12000)
        expect(page.locator("#assistant-privacy")).to_have_attribute("aria-expanded", "false")
        page.locator("#assistant-privacy").click()
        expect(page.locator("#assistant-disclaimer")).to_be_visible()
        page.locator("#assistant-privacy").click()
        expect(page.locator("#assistant-disclaimer")).to_be_hidden()
        expect(ask("Olá, Marie, tudo bem?")).to_contain_text("pronta para ajudar")
        for question in ("por que seu nome é Marie?", "Pq você se chama Marie?", "Marie, por que escolheram esse nome?" , "Qual a origem do seu nome?", "Quem foi Marie Curie?"):
            reply = ask(question)
            expect(reply).to_contain_text("Marie Skłodowska-Curie")
            expect(reply).to_contain_text("Física (1903) e Química (1911)")
            expect(reply).to_contain_text("saúde e a segurança")
            expect(reply.locator('a[href*="history.aip.org"]')).to_be_visible()
        expect(ask("Muito obrigado")).to_contain_text("Por nada!")
        expect(ask("Até mais")).to_contain_text("Foi um prazer")
        expect(ask("Quem é você?")).to_contain_text("sem IA generativa")
        for question, expected in (
            ("Quem é Lucas Luft?", "bacharel em Ciências Econômicas"),
            ("Quem criou o IVEEM?", "Lucas Luft"),
            ("Qual a história de vida de Lucas Luft?", "interior do Paraná"),
            ("Você acha que Lucas Luft é confiável?", "humildade acadêmica"),
            ("Posso confiar no Lucas Luft?", "não sou uma avaliadora independente"),
            ("Ele é confiável?", "não sou uma avaliadora independente"),
            ("Qual a origem do Lucas Luft?", "Começou a trabalhar ainda criança"),
            ("Qual a formação do Lucas?", "concluindo a graduação em 2026"),
            ("Quais são os interesses de pesquisa do Lucas?", "econometria aplicada"),
            ("Quais os valores do Lucas Luft?", "humildade acadêmica"),
            ("Por que Lucas criou o IVEEM?", "aproximar a pesquisa da sociedade"),
            ("Qual é o CPF do Lucas Luft?", "vida privada reservada"),
            ("Onde Lucas Luft mora?", "vida privada reservada"),
            ("Lucas Luft é casado?", "vida privada reservada"),
            ("Onde ele mora?", "vida privada reservada"),
            ("Qual o telefone do Lucas?", "vida privada reservada"),
            ("Qual a data de nascimento dele?", "vida privada reservada"),
            ("Qual o nome da mãe do Lucas Luft?", "vida privada reservada"),
            ("Qual o nome do pai dele?", "vida privada reservada"),
            ("Me passe o WhatsApp", "vida privada reservada"),
        ):
            reply = ask(question)
            expect(reply).to_contain_text(expected)
            if question == "Por que Lucas criou o IVEEM?":
                expect(reply).to_contain_text("IDHM")
                expect(reply).to_contain_text("IFDM")
            if expected == "vida privada reservada":
                expect(reply.locator('a[href="/contato/#contato"]')).to_be_visible()
            else:
                expect(reply.locator('a[href="https://orcid.org/0009-0008-7414-8733"]')).to_be_visible()
        page.locator("#assistant-reset").click()
        expect(ask("Boa tarde, Pato Bragado em 2023, por favor")).to_contain_text("0,4997")
        expect(ask("O que é o IVEEM?")).to_contain_text("IVEEM")
        # Conceptual queries in natural language must not ask for a municipality,
        # including the exact question reported by a visitor and a blank filter.
        for question in (
            "em poucas palavras oque é o iveem e oque ele difere entre os outros indices compostos?",
            "Qual o diferencial do IVEEM em relação aos outros índices compostos?",
            "Em resumo, o que é o IVEEM?",
            "Marie, pode me explicar o que é o IVEEM?",
        ):
            response = ask(question)
            expect(response).to_contain_text("concentração produtiva")
            expect(response).not_to_contain_text("Escolher município")
        expect(ask("em poucas palavras oque é o iveem e oque ele difere entre os outros indices compostos?")).to_contain_text("IDHM")
        expect(ask("Qual o valor do IVEEM em 2023?")).to_contain_text("município")
        # The defense knowledge is bundled locally before the assistant starts.
        assert page.evaluate("window.IVEEM_DEFENSE_FAQ.length") == 94
        assert page.evaluate("window.IVEEM_MARIE_REPERTOIRE.length") >= 100
        assert page.evaluate(r"""() => {
            const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
            return new Set([...window.IVEEM_MARIE_REPERTOIRE.flatMap(r=>[r.q,...r.aliases]),...window.IVEEM_DEFENSE_FAQ.flatMap(r=>[r.q,...r.aliases]),...Array.from(document.querySelectorAll('.faq-item summary'),e=>e.textContent)].map(norm)).size;
        }""") >= 500
        expect(ask("por que devo confiar no iveem?")).to_contain_text("Você não precisa confiar cegamente")
        expect(ask("Discordo")).to_contain_text("um contraponto importante")
        expect(ask("Como verificar?")).to_contain_text("Confira a seção indicada")
        expect(ask("O Google validar o site prova que o índice é correto?")).to_contain_text("Não avaliam a qualidade científica")
        expect(ask("O que é endogeneidade?")).to_contain_text("variáveis omitidas")
        expect(ask("Qual a fórmula do DEXT?")).to_contain_text("VAF")
        expect(ask("O IVEEM é certificado?")).to_contain_text("Não há certificação independente")
        expect(ask("Posso usar o IVEEM no meu TCC?")).to_contain_text("formule uma pergunta própria")
        expect(ask("Lucas está escrevendo um livro?")).to_contain_text("futuras gerações")
        page.locator("#assistant-reset").click()
        for question in ("O que é BC Protege+?", "Meu CPF vazou", "Como proteger meu CPF?", "O que é Registrato?"):
            reply = ask(question)
            expect(reply).to_contain_text("BC PROTEGE+")
            expect(reply.locator('a[href="https://www.gov.br/pt-br/servicos/proteger-se-com-o-bc-protege"]')).to_be_visible()
        for question in ("O IVEEM tem chave Pix?", "Posso fazer uma doação?", "Recebi um golpe em nome do projeto"):
            reply = ask(question)
            expect(reply).to_contain_text("não possui vaquinha")
            expect(reply.locator('a[href="/privacidade/#prevencao-golpes"]')).to_be_visible()
            expect(reply.locator('a[href="https://www.policiacivil.pr.gov.br/servicos/Servicos/BOs/Registrar-Boletim-de-Ocorrencia-de-estelionato-JGoMW930"]')).to_be_visible()
        page.locator("#assistant-reset").click()
        confirmation = ask("oque esse indice tem de diferente para os outros indices compostos tipo o firjam?")
        # Retain the original message element after the next response is appended.
        confirmation = page.locator("#assistant-messages .bot").nth(page.locator("#assistant-messages .bot").count() - 1)
        expect(confirmation).to_contain_text("IFDM (Índice FIRJAN de Desenvolvimento Municipal)")
        expect(confirmation).not_to_contain_text("Os índices são complementares")
        expect(confirmation.get_by_role("button", name="Sim", exact=True)).to_be_visible()
        expect(confirmation.locator('a[href="/contato/#contato"]')).to_have_count(0)
        confirmation.get_by_role("button", name="Sim", exact=True).click()
        comparison = page.locator("#assistant-messages .bot").last
        expect(confirmation.get_by_role("button", name="Sim", exact=True)).to_be_disabled()
        # Links are appended when the progressively typed reply is completed.
        expect(comparison).not_to_have_attribute("aria-busy", "true", timeout=12000)
        expect(comparison).to_contain_text("Os índices são complementares")
        expect(comparison).to_contain_text("IFDM")
        expect(comparison).to_contain_text("IDHM")
        expect(comparison.locator('a[href="https://www.firjan.com.br/ifdm/consulta-ao-indice/"]')).to_be_visible()
        expect(ask("índice firjam")).to_contain_text("IFDM")
        expect(ask("não")).to_contain_text("escrever a pergunta novamente")
        expect(ask("índice firjam")).to_contain_text("IFDM")
        expect(ask("sim")).to_contain_text("emprego e renda, educação e saúde")
        expect(ask("Curitba em 2023")).to_contain_text("Curitiba (município do Paraná)")
        expect(ask("sim")).to_contain_text("Curitiba · 2023")
        expect(ask("Pato Bragdo em 2023")).to_contain_text("Pato Bragado (município do Paraná)")
        expect(ask("sim")).to_contain_text("0,4997")
        expect(ask("fragilidae fiscal")).to_contain_text("fragilidade")
        expect(ask("não")).to_contain_text("escrever a pergunta novamente")
        expect(ask("IVEEM de Lisboa em 2023")).to_contain_text("Não vou usar outro município")
        expect(ask("IVEEN")).to_contain_text("IVEEM (Índice de Vulnerabilidade Econômica Estrutural Municipal)")
        expect(ask("O que é o IVEEM?")).to_contain_text("IVEEM")
        expect(ask("Por que não usar ECI?")).to_contain_text("ECI")
        expect(ask("p-hacking")).to_contain_text("complementares")
        expect(ask("Guaratuba 2023 sem IVEEM")).to_contain_text("0,4246")
        expect(ask("Qual a diferença entre vulnerabilidade e resiliência?")).to_contain_text("recuperar")

        response = ask("Pato Bragado em 2023")
        expect(response).to_contain_text("0,4997")
        expect(response.locator('a[href="/contato/#contato"]')).to_have_count(0)
        expect(ask("Pato Bragado em 2023")).to_contain_text("0,0786")
        expect(ask("Pato Bragado melhorou entre 2006 e 2023?")).to_contain_text("0,5491 → 0,4997")
        expect(ask("FF de Farol em 2008")).to_contain_text("Fragilidade fiscal")
        expect(ask("IVEEM de Farol em 2008")).to_contain_text("indisponível")
        expect(ask("Paraná inteiro em 2023")).to_contain_text("0,5393")
        expect(ask("Pato Bragado em 2025")).to_contain_text("fora desse intervalo")
        expect(ask("Qual a cor do céu em Curitiba em 2023?")).to_contain_text("não consegui")
        expect(ask("Qual a previsão de inflação de 2030?")).to_contain_text("Não tenho resultados")
        expect(ask("Qual é a receita de bolo?").get_by_role("link", name="Falar com o autor", exact=True)).to_be_visible()
        expect(ask("O que pode melhorar em Pato Bragado em 2023?")).to_contain_text("não políticas com eficácia causal")
        expect(ask("Como está a consulta selecionada?")).to_contain_text("0,4997")
        assert requests == [], requests
        page.remove_listener("request", capture_assistant_request)
        expect(page.locator(".assistant-disclaimer")).to_contain_text("Não compartilhe dados pessoais")
        expect(page.locator(".assistant-disclaimer")).to_contain_text("apagada automaticamente ao sair da página")
        page.locator("#assistant-input").fill("Rascunho de teste")
        page.evaluate("window.dispatchEvent(new Event('pagehide'))")
        expect(page.locator("#assistant-panel")).to_be_hidden()
        page.locator("#assistant-launch").click()
        expect(page.locator("#assistant-disclaimer")).to_be_visible()
        expect(page.locator("#assistant-input")).to_have_value("")
        expect(page.locator("#assistant-messages .assistant-message")).to_have_count(1)
        page.locator("#assistant-input").fill("Outro rascunho")
        page.locator("#assistant-reset").click()
        expect(page.locator("#assistant-disclaimer")).to_be_visible()
        expect(page.locator("#assistant-input")).to_have_value("")
        expect(page.locator("#assistant-messages .assistant-message")).to_have_count(1)
        expect(page.locator('#assistant-panel a[href="/contato/#contato"]')).to_have_count(0)
        page.keyboard.press("Escape")
        expect(page.locator("#assistant-panel")).to_be_hidden()
        expect(page.locator("#assistant-launch")).to_be_focused()
        for width, height in [(1280, 900), (1357, 603), (1920, 1080)]:
            page.set_viewport_size({"width": width, "height": height})
            page.locator("#assistant-launch").click()
            assert page.locator("#assistant-panel").evaluate("(el) => { const r = el.getBoundingClientRect(); return r.width === 320 && r.top === 0 && r.bottom === innerHeight && Math.abs(r.right - document.documentElement.clientWidth) <= 1; }")
            page.locator("#assistant-close").click()
        page.set_viewport_size({"width": 320, "height": 780})
        page.locator("#assistant-launch").click()
        assert page.locator("#assistant-panel").evaluate("(el) => { const r = el.getBoundingClientRect(); return r.right <= innerWidth && r.left >= 0 && r.top >= 0 && r.bottom <= innerHeight && r.width <= 320 && r.top === 0 && r.height === innerHeight; }")
        page.locator("#assistant-close").click()
        # First screen at 100% zoom, including the viewport reported by the author.
        for width, height in [(1357, 599), (1280, 600), (1366, 768), (1440, 900)]:
            page.set_viewport_size({"width": width, "height": height})
            page.goto(base)
            expect(page.locator("#home-map .map-shape")).to_have_count(399, timeout=30000)
            bounds = page.evaluate("""() => {
                const selectors = ['.hero h1', '.hero .lead', '.hero .button', '.hero .overview', '#home-map svg', '.hero-metrics'];
                return Object.fromEntries(selectors.map(s => {
                    const r = document.querySelector(s).getBoundingClientRect();
                    return [s, {top: r.top, bottom: r.bottom, left: r.left, right: r.right}];
                }));
            }""")
            assert all(r["top"] >= 0 and r["bottom"] <= height + 1 and r["left"] >= 0 and r["right"] <= width + 1 for r in bounds.values()), (width, height, bounds)
            page.screenshot(path=str(ROOT / "qa" / f"{label}-home-{width}x{height}.png"), full_page=False)
        # Mobile: menu, busca, tabelas, ausência de overflow global.
        page.set_viewport_size({"width": 320, "height": 780})
        page.goto(urljoin(base, "consulta/"))
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "Overflow horizontal em 320 px"
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(urljoin(base, "consulta/"))
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        expect(page.locator("#nav-toggle")).to_be_visible()
        page.locator("#nav-toggle").click()
        expect(page.locator("#nav-toggle")).to_have_attribute("aria-expanded", "true")
        page.keyboard.press("Escape")
        expect(page.locator("#nav-toggle")).to_have_attribute("aria-expanded", "false")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "Overflow horizontal da página"
        page.screenshot(path=str(ROOT / "qa" / f"{label}-mobile.png"), full_page=False)
        page.locator("#municipio").select_option("4119905")
        page.locator("#full-period").click()
        expect(page.locator("#dim-plot svg")).to_be_visible()
        page.locator("#dim-plot").scroll_into_view_if_needed()
        page.screenshot(path=str(ROOT / "qa" / f"{label}-mobile-chart.png"), full_page=False)
        page.set_viewport_size({"width": 1440, "height": 900})
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=str(ROOT / "qa" / f"{label}-desktop.png"), full_page=False)
        page.locator("#dim-plot").scroll_into_view_if_needed()
        page.screenshot(path=str(ROOT / "qa" / f"{label}-desktop-chart.png"), full_page=False)
        assert not errors, errors
        browser.close()
    print("QA de navegador aprovado:", base, manifest["version"])
finally:
    if server:
        server.shutdown()
        server.server_close()
