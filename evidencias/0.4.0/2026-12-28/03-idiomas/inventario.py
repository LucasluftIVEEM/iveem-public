"""Report native locale coverage of rendered public UI states, without remote translation.
Unchanged unlisted strings are review candidates, not necessarily untranslated prose:
proper names, citations, acronyms and technical labels may legitimately be identical.
"""

import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path.cwd()
BASE = "https://iveem.com.br"
ROUTES = [
    "/",
    "/consulta/",
    "/metodologia/",
    "/dados/",
    "/comparador/",
    "/boletim-semanal/",
    "/perguntas/",
    "/sobre/",
    "/contato/",
    "/privacidade/",
    "/informacoes-legais.html",
    "/licenca-dados-v1.html",
]
LOCALES = ["pt-PT", "en-US", "en-GB", "es", "fr", "zh", "hi", "ar", "bn", "id", "ur"]
REPORT = {}


def capture(page, name):
    result = page.evaluate(
        """locales => {
        if (!window.IVEEM_LANGUAGE?.translateText) throw new Error("Native language API unavailable");
        const texts = new Set();
        const excluded = 'script,style,noscript,template,.formula,svg title,canvas,option,#iveem-language-control,#iveem-language-note,[aria-hidden="true"]';
        const visible = e => e && !e.closest(excluded) && e.getClientRects().length &&
            getComputedStyle(e).visibility !== 'hidden';
        const add = s => {
            s = String(s || '').trim();
            if (s && /\\p{L}/u.test(s)) texts.add(s);
        };
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        while (walker.nextNode()) {
            const n = walker.currentNode;
            // Glossary buttons visually split a sentence. The catalogue translates
            // the complete run, never the artificial fragments around a button.
            if (visible(n.parentElement)) add(n.parentElement.closest('.abbr-text')?.textContent ?? n.nodeValue);
        }
        for (const e of document.querySelectorAll('[aria-label],[title],[placeholder],[alt]')) {
            if (visible(e)) for (const a of ['aria-label','title','placeholder','alt']) add(e.getAttribute(a));
        }
        add(document.title);
        add(document.querySelector('meta[name="description"]')?.content);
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
    }""",
        LOCALES,
    )
    REPORT[name] = result
    print(
        name,
        result["distinctStrings"],
        {l: x["review"] for l, x in result["counts"].items()},
        flush=True,
    )


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/chromium")
    page = browser.new_page(locale="pt-BR")
    for route in ("/", "/boletim-semanal/", "/boletim-semanal/001/"):
        page.goto(BASE + route, wait_until="networkidle")
        capture(page, route)
    browser.close()
Path(__file__).with_name("inventario-producao.json").write_text(
    json.dumps(REPORT, ensure_ascii=False, indent=2) + "\n"
)
