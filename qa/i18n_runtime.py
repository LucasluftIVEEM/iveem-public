"""Report native locale coverage of rendered public UI states, without remote translation.
Unchanged unlisted strings are review candidates, not necessarily untranslated prose:
proper names, citations, acronyms and technical labels may legitimately be identical.
"""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:8765"
ROUTES = ["/", "/consulta/", "/metodologia/", "/dados/", "/comparador/",
          "/boletim-semanal/", "/perguntas/", "/sobre/", "/contato/",
          "/privacidade/", "/informacoes-legais.html", "/licenca-dados-v1.html"]
LOCALES = ["pt-PT", "en-US", "en-GB", "es", "fr", "zh", "hi", "ar", "bn", "id", "ur"]
REPORT = {}

def capture(page, name):
    result = page.evaluate("""locales => {
        if (!window.IVEEM_LANGUAGE?.translateText) throw new Error("Native language API unavailable");
        const texts = new Set();
        const excluded = 'script,style,noscript,template,svg,canvas,option,#iveem-language-control,#iveem-language-note,[aria-hidden="true"]';
        const visible = e => e && !e.closest(excluded) && e.getClientRects().length &&
            getComputedStyle(e).visibility !== 'hidden';
        const add = s => {
            s = String(s || '').trim();
            if (s && /\\p{L}/u.test(s)) texts.add(s);
        };
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        while (walker.nextNode()) {
            const n = walker.currentNode;
            if (visible(n.parentElement)) add(n.nodeValue);
        }
        for (const e of document.querySelectorAll('[aria-label],[title],[placeholder],[alt]')) {
            if (visible(e)) for (const a of ['aria-label','title','placeholder','alt']) add(e.getAttribute(a));
        }
        add(document.title);
        const counts = Object.fromEntries(locales.map(l => [l,{translated:0,explicitIdentity:0,review:0}]));
        const candidates = [];
        for (const source of texts) {
            const missing = [];
            for (const l of locales) {
                const value = window.IVEEM_LANGUAGE.translateText(source,l);
                const explicit = l === 'pt-PT' ? window.IVEEM_NATIVE_I18N[source]?.[1] :
                    l.startsWith('en-') ? window.IVEEM_NATIVE_I18N[source]?.[0] :
                    window.IVEEM_NATIVE_EXTRA[source]?.[l];
                if (value && value !== source) counts[l].translated++;
                else if (typeof explicit === 'string' && explicit.trim()) counts[l].explicitIdentity++;
                else { counts[l].review++; missing.push(l); }
            }
            if (missing.length) candidates.push({source,locales:missing});
        }
        return {distinctStrings:texts.size,counts,candidates};
    }""", LOCALES)
    REPORT[name] = result
    print(name, result["distinctStrings"], {l: x["review"] for l,x in result["counts"].items()}, flush=True)

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(locale="pt-BR", viewport={"width":1440,"height":900})
    ctx.add_init_script("Object.defineProperty(window,'Translator',{value:undefined,configurable:true});")
    page = ctx.new_page()
    for route in ROUTES:
        response = page.goto(BASE+route, wait_until="networkidle")
        assert response.status == 200, route
        capture(page, route)
    page.goto(BASE+"/consulta/", wait_until="networkidle")
    page.locator("#municipio").select_option("4100103")
    page.locator("#ano-inicial").select_option("2022")
    page.locator("#ano-final").select_option("2023")
    expect(page.locator("#dim-plot svg")).to_be_visible()
    capture(page, "municipality-2022-2023")
    page.locator("#ano-inicial").select_option("2023")
    capture(page, "municipality-2023")
    page.locator("#ano-inicial").select_option("2006")
    page.locator("#territory-scope").select_option("parana")
    expect(page.locator("#pr-plot svg")).to_be_visible()
    capture(page, "parana-2006-2023")
    page.goto(BASE+"/comparador/",wait_until="networkidle")
    page.locator("#compare-a").select_option("4100103")
    page.locator("#compare-b").select_option("4100202")
    page.locator("#compare-year").select_option("2023")
    expect(page.locator("#compare-table tr")).to_have_count(5)
    capture(page, "comparison-2023")
    browser.close()

output = ROOT/"qa"/"i18n-runtime-report.json"
output.write_text(json.dumps({"locales":LOCALES,"states":REPORT},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("Saved review candidates:", output, flush=True)
