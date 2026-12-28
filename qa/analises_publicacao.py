"""Verifica o acesso público às análises e gera os anexos do boletim, se solicitado."""
import csv
import io
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = "http://127.0.0.1:8765/"
LANGS = "en-US en-GB es fr zh hi ar bn id ur pt-PT pt-BR".split()
ROOT = Path(__file__).resolve().parents[1]

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    context = browser.new_context(viewport={"width": 360, "height": 830}, locale="pt-BR",
                                  reduced_motion="reduce")
    page = context.new_page()
    errors, years = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: years.append(r.url.split("/")[-1])
            if "/data/receitas/20" in r.url else None)
    page.goto(BASE, wait_until="networkidle")
    page.locator("#home-bulletin-link").click()
    destaque = page.url
    expect(page.locator("main a[download]").first).to_be_visible()
    page.locator('main a[href="/boletim-semanal/"]').first.click()
    expect(page.locator('section[aria-labelledby="latest"] a').first).to_have_attribute(
        "href", "/" + destaque.removeprefix(BASE))
    acervo = page.locator('section[aria-labelledby="archive"]')
    acervo.locator('a[href="/boletim-semanal/001/"]').click()
    expect(page.locator("#cp-map path")).to_have_count(399)
    page.select_option("#cp-town", "4106902")
    expect(page.locator("#cp-result")).to_contain_text("Curitiba · CP 0,0520")
    expect(page.locator("#ed-out")).to_contain_text("0,2350 p.p.")
    page.locator("#ed-food").fill("2")
    expect(page.locator("#ed-out")).to_contain_text("0,4000 p.p.")
    page.locator("#ed-reset").click()
    expect(page.locator("#ed-out")).to_contain_text("0,2350 p.p.")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    with page.expect_download() as event:
        page.locator('main a[download]').first.click()
    pdf = ROOT / "boletim-semanal" / "001" / "IVEEM-Boletim-001-2026-12-28.pdf"
    assert event.value.path().read_bytes() == pdf.read_bytes()
    print("Destaque e acervo conferidos, incluindo mapa, simulador e PDF da edição 001.")
    page.locator('main a[href="/boletim-semanal/"]').first.click()
    acervo.locator('a[href="/analises/#boletim"]').click()
    expect(page.locator("#boletim")).to_be_visible()
    assert not years
    for button, name in [("issue-text", "07-boletim.txt"), ("issue-export", "07-memoria.csv")]:
        with page.expect_download() as event:
            page.locator("#" + button).click()
        s = event.value.path().read_text(encoding="utf-8")
        if name.endswith(".csv"):
            table = list(csv.reader(io.StringIO(s), delimiter=";"))
            assert len(table) == 400 and len(set(r[1] for r in table[1:])) == 399
            assert sum(float(r[7].replace(",", ".")) < 0 < float(r[8].replace(",", "."))
                       for r in table[1:]) == 39
        else:
            assert "26,7%" in s and "39 municípios" in s and "Minuta" not in s
        path = ROOT / "analises" / name
        if "--gerar" in sys.argv:
            path.write_text(s.rstrip() + "\n", encoding="utf-8")
        else:
            assert s.rstrip() == path.read_text(encoding="utf-8").rstrip()
    print("Boletim e memória de 399 municípios conferidos.")
    page.route("**/receitas/2023.json", lambda r: r.fulfill(status=200, body="{}"), times=1)
    page.locator("#issue-fiscal").click()
    expect(page.locator("#reload-accounts")).to_be_visible()
    expect(page.locator("#ledger")).to_be_hidden()
    expect(page.locator("#fiscal-summary")).to_contain_text("FF")
    page.locator("#reload-accounts").click()
    expect(page.locator("#ledger")).to_be_visible()
    assert years == ["2023.json", "2023.json"]
    for y in range(2006, 2024):
        page.select_option("#year", str(y))
        expect(page.locator("#ledger")).to_be_visible()
        expect(page.locator("#source-title")).to_contain_text(f"Curitiba · {y}")
        assert page.locator("#account-table tr").count() > 1
    assert len(years) == 19
    print("18 exercícios carregados sob demanda, com recusa de arquivo adulterado e nova tentativa.")
    for lang in LANGS:
        page.locator("#iveem-language-control summary").click()
        page.select_option("#iveem-language-control select", lang)
        expect(page.locator("html")).to_have_attribute("lang", lang)
        anchor = page.locator('nav a[href="#fiscal"]')
        title = page.evaluate("window.IVEEM_LANGUAGE.translateText('Diagnóstico fiscal')")
        expect(anchor).to_contain_text(title)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), lang
        assert page.locator("#city").input_value() == "4106902"
        assert page.locator("#year").input_value() == "2023"
    assert not errors, errors
    print("Navegação, seletor em 12 idiomas e filtros preservados em 360 px.")
    browser.close()
