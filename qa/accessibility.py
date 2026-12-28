"""Auditoria automatizada de acessibilidade (axe-core), sem confundir teste com certificação WCAG."""
import json
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
AXE = Path(os.environ.get("AXE_JS", "/tmp/iveem-axe/node_modules/axe-core/axe.min.js"))
assert AXE.is_file(), AXE
base = os.environ.get("BASE_URL", "").strip()
label = "production" if base else "local"
server = None
if not base:
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
base = base.rstrip("/") + "/"
results = []
tags = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(**({"executable_path": os.environ["CHROME"]} if "CHROME" in os.environ else {}))
        page = browser.new_page(locale="pt-BR", viewport={"width": 1440, "height": 900})
        page.goto(base + "consulta/", wait_until="domcontentloaded")
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        expect(page.locator("#result-map .map-shape")).to_have_count(399)
        def audit(name):
            if not page.evaluate("typeof window.axe !== 'undefined'"):
                page.add_script_tag(path=str(AXE))
            raw = page.evaluate("(tags) => axe.run(document, {runOnly:{type:'tag',values:tags}})", tags)
            out = {"state": name, "axe_version": raw["testEngine"]["version"],
                   "passes": len(raw["passes"]),
                   "inapplicable": len(raw["inapplicable"]),
                   "violations": [{k: v[k] for k in ("id", "impact", "description", "help", "helpUrl", "nodes")} for v in raw["violations"]],
                   "incomplete": [{"id": v["id"], "help": v["help"], "nodes": len(v["nodes"])} for v in raw["incomplete"]]}
            results.append(out)
            print(name, "violations=", len(out["violations"]), "manual=", len(out["incomplete"]), flush=True)
            for v in out["violations"]:
                print(v["id"], v["impact"], [n["target"] for n in v["nodes"]][:12], flush=True)
        audit("desktop inicial")
        page.keyboard.press("Tab")
        expect(page.locator(".skip")).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.locator("#principal")).to_be_focused()
        page.goto(base + "comparador/")
        page.locator("#compare-a").select_option("4119905")
        page.locator("#compare-b").select_option("4106902")
        expect(page.locator("#compare-reading")).to_contain_text("IVEEM agregado")
        audit("desktop comparação")
        page.goto(base + "perguntas/")
        page.locator("#faq-search").fill("vulnerabilidade")
        page.locator(".faq-item:visible summary").first.click()
        audit("desktop FAQ aberto")
        for route in ("metodologia/", "dados/", "boletim-semanal/", "boletim-semanal/001/",
                      "ciencia/relatorio.html", "sobre/", "contato/", "privacidade/"):
            page.goto(base + route)
            if route == "boletim-semanal/":
                expect(page.locator(".bi-grid[aria-label]")).to_have_attribute("role", "group")
            elif route == "boletim-semanal/001/":
                expect(page.locator('.ed-refs .abbr-help[data-term="IVEEM"]')).to_be_visible()
                expect(page.locator('.ed-refs a[href="/dados/"]')).to_be_visible()
            elif route == "ciencia/relatorio.html":
                expect(page.locator("#bootstrap-reproducao")).to_be_visible()
            audit("desktop " + route)
        page.goto(base + "consulta/")
        page.set_viewport_size({"width": 390, "height": 844})
        page.locator("#nav-toggle").click()
        expect(page.locator("#nav-toggle")).to_have_attribute("aria-expanded", "true")
        audit("mobile menu aberto")
        page.keyboard.press("Escape")
        expect(page.locator("#nav-toggle")).to_have_attribute("aria-expanded", "false")
        page.goto(base + "?municipio=4107553&inicio=2008&fim=2008#resultados")
        expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
        expect(page.locator("#selection-alert")).to_contain_text("CNAE incompleta")
        audit("mobile ausência e ressalvas")
        for theme in ("gray", "black"):
            page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(base + "?municipio=4118451&inicio=2023&fim=2023#resultados")
            expect(page.locator("#data-load-status")).to_contain_text("7.182", timeout=45000)
            page.locator("#theme-menu summary").click()
            page.locator(f'#theme-menu input[value="{theme}"]').check()
            page.locator("#theme-menu summary").click()
            expect(page.locator("html")).to_have_attribute("data-theme", theme)
            audit(theme + " consulta anual")
            page.locator("#ano-final").select_option("2016")
            expect(page.locator("#period-error")).to_be_visible()
            audit(theme + " período inválido")
            page.set_viewport_size({"width": 390, "height": 844})
            page.locator("#municipio-busca").fill("Pato")
            expect(page.locator("#municipio-sugestoes")).to_be_visible()
            audit(theme + " mobile sugestões")
        browser.close()
finally:
    report = {"url": base, "scope": "WCAG A/AA automatizável, 19 estados incluindo boletim, relatório e temas escuros. A revisão manual continua necessária.",
              "results": results}
    Path(os.environ.get("AXE_REPORT", ROOT / "qa" / f"{label}-axe.json")).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if server:
        server.shutdown()
        server.server_close()
assert len(results) == 19, "Estados incompletos"
assert not any(r["violations"] for r in results), "Existem violações automatizadas; consultar JSON"
print("Acessibilidade automatizada aprovada:", base)
