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
    }""", LOCALES)
    REPORT[name] = result
    print(name, result["distinctStrings"], {l: x["review"] for l,x in result["counts"].items()}, flush=True)

def verify_switches(page, selectors):
    """Check the actual DOM, including sentences decorated by the glossary."""
    originals = {selector: page.locator(selector).first.text_content().strip()
                 for selector in selectors}
    for locale in LOCALES + ["pt-BR"]:
        page.locator("#iveem-language-control summary").click()
        page.locator("#iveem-language-control select").select_option(locale)
        expect(page.locator("html")).to_have_attribute("lang", locale)
        expect(page.locator("main")).to_have_attribute("dir", "rtl" if locale in ("ar", "ur") else "ltr")
        expected = page.evaluate("""sources => sources.map(s =>
            window.IVEEM_LANGUAGE.translateText(s))""", list(originals.values()))
        for (selector, source), translated in zip(originals.items(), expected):
            if locale not in ("pt-BR", "pt-PT"):
                assert translated != source, (locale, selector, source)
            expect(page.locator(selector).first).to_have_text(translated, use_inner_text=False)
        if locale == "pt-BR":
            assert expected == list(originals.values())



def verify_metadata(page):
    """Check the live document, including the accessible label of the chat log."""
    failures = page.evaluate("""locales => {
        const selector = document.querySelector("#iveem-language-control select");
        const meta = [...document.head.querySelectorAll('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"],meta[property="og:title"],meta[name="twitter:title"]')];
        const chat = document.querySelector('#assistant-messages');
        const inputs = [document.title,...meta.map(m => m.content)];
        if (chat) inputs.push(chat.getAttribute('aria-label'));
        const failures = [];
        for (const locale of locales) {
            selector.value = locale;
            selector.dispatchEvent(new Event('change'));
            const actual = [document.title,...meta.map(m => m.content)];
            if (chat) actual.push(chat.getAttribute('aria-label'));
            inputs.forEach((s,i) => {
                const expected = window.IVEEM_LANGUAGE.translateText(s, locale);
                if (!s || !expected || actual[i] !== expected ||
                    (!locale.startsWith("pt") && i > 0 && s.length > 35 && expected === s))
                    failures.push([locale, s, actual[i]]);
            });
        }
        return failures;
    }""", LOCALES + ["pt-BR"])
    assert not failures, (page.url, failures[:3])


def verify_local_scores(page):
    """Use the real form and skip animation. No translation API or remote services."""
    questions = {
        "pt-BR": "Qual foi o IVEEM de Curitiba em 2023?",
        "pt-PT": "Qual foi a pontuação do IVEEM de Curitiba em 2023?",
        "en-US": "What was the IVEEM score for Curitiba in 2023?",
        "en-GB": "What was the IVEEM of Curitiba in 2023?",
        "es": "¿Cuál fue la puntuación del IVEEM de Curitiba en 2023?",
        "fr": "Quel était le score de l’IVEEM de Curitiba en 2023 ?",
        "zh": "Curitiba 2023年的IVEEM得分是多少？",
        "hi": "Curitiba का २०२३ में IVEEM स्कोर क्या था?",
        "ar": "ما هي درجة IVEEM في Curitiba عام ٢٠٢٣؟",
        "bn": "Curitiba এর ২০২৩ সালের IVEEM স্কোর কত ছিল?",
        "id": "Berapa skor IVEEM Curitiba pada tahun 2023?",
        "ur": "Curitiba کا ۲۰۲۳ میں IVEEM اسکور کیا تھا؟",
    }
    page.locator("#assistant-launch").click()
    for locale in LOCALES + ["pt-BR"]:
        responses = page.evaluate("""([locale,prompt]) => {
            const el = id => document.getElementById(id);
            const select = document.querySelector("#iveem-language-control select");
            select.value = locale;
            select.dispatchEvent(new Event("change"));
            el("assistant-reset").click();
            function ask(question) {
                el("assistant-input").value = question;
                el("assistant-form").requestSubmit();
                const response = el("assistant-messages").lastElementChild;
                response.querySelector("button")?.click();
                return response.querySelector("p").textContent;
            }
            const tr = s => window.IVEEM_LANGUAGE.translateText(s);
            const source = tr("Fonte: base pública do IVEEM. Escores não são probabilidades de crise.");
            const missing = tr("Ausência não é zero.");
            return {single: ask(prompt), missingYear: ask("Pato Branco 2008"),
                    comparison: ask("IVEEM Curitiba 2006 2023"), source, missing,
                    fiscal: ask(tr("Fragilidade fiscal") + " Pato Branco 2008"),
                    unknown: ask("IVEEM Curitiba Atlantis 2023"), invalid: ask("IVEEM Curitiba 2030")};
        }""", [locale, questions[locale]])
        assert "0,3896" in responses["single"] and "Curitiba" in responses["single"], locale
        assert "0,8496" in responses["missingYear"] and "Pato Branco" in responses["missingYear"], locale
        assert "0,4151 → 0,3896" in responses["comparison"], locale
        assert "0,8496" in responses["fiscal"] and "FF" in responses["fiscal"], locale
        assert "BSOF" not in responses["fiscal"], locale
        for field in ("single", "missingYear", "comparison"):
            assert responses["source"] in responses[field], (locale, field)
        assert "0,3896" not in responses["unknown"] and "0,5370" not in responses["unknown"], locale
        if locale != "pt-BR":
            assert responses["missing"] in responses["missingYear"], locale
            assert "2006" in responses["invalid"] and "2023" in responses["invalid"], locale
    page.locator("#assistant-close").click()


with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(locale="pt-BR", viewport={"width":1440,"height":900})
    ctx.add_init_script("Object.defineProperty(window,'Translator',{value:undefined,configurable:true});")
    page = ctx.new_page()
    for route in ROUTES:
        response = page.goto(BASE+route, wait_until="networkidle")
        assert response.status == 200, route
        capture(page, route)
        verify_metadata(page)
    page.goto(BASE+"/consulta/", wait_until="networkidle")
    page.locator("#municipio").select_option("4100103")
    page.locator("#ano-inicial").select_option("2022")
    page.locator("#ano-final").select_option("2023")
    expect(page.locator("#dim-plot svg")).to_be_visible()
    capture(page, "municipality-2022-2023")
    verify_switches(page, ["#data-load-status", "#detail-ff", "#quick-verdict-note",
                           "#period-summary .period-stat", "#policy-cards .policy-signal"])
    page.locator("#municipio").select_option("4118501")
    page.locator("#ano-inicial").select_option("2008")
    page.locator("#ano-final").select_option("2008")
    capture(page, "municipality-missing-2008")
    verify_switches(page, ["#selection-alert li:last-child", "#detail-cp", "#annual-table td:last-child"])
    page.locator("#municipio").select_option("4100103")
    page.locator("#ano-final").select_option("2023")
    page.locator("#ano-inicial").select_option("2023")
    capture(page, "municipality-2023")
    verify_local_scores(page)
    # When clipboard access is denied, the portal inserts a read-only input.
    page.evaluate("""() => Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: () => Promise.reject(new Error('Clipboard unavailable'))},
        configurable: true
    })""")
    # Filtering must update the translated page. Exports use a separate DOM.
    for locale in ("en-GB", "ar"):
        page.locator("#iveem-language-control summary").click()
        page.locator("#iveem-language-control select").select_option(locale)
        page.locator("#ano-inicial").select_option("2022")
        expect(page.locator("#detail-ff")).to_contain_text("2023")
        page.locator("#share-selection").click()
        shared = page.locator("#share-status input")
        link_label = page.evaluate("window.IVEEM_LANGUAGE.translateText('Link da consulta')")
        assert link_label != "Link da consulta"
        expect(shared).to_have_attribute("aria-label", link_label)
        assert "municipio=4100103" in shared.input_value()

        help_button = page.locator('#municipal-results .series .abbr-help[data-term="CP"]').first
        help_button.scroll_into_view_if_needed()
        help_button.focus()
        expect(page.locator("#abbr-tooltip")).to_be_visible()
        expect(page.locator("#abbr-tooltip p")).to_contain_text(
            "Higher scores" if locale == "en-GB" else "الدرجة الأعلى")
        page.keyboard.press("Escape")
        with page.expect_popup() as popup:
            page.locator("#export-report").click()
        report = popup.value
        expect(report.locator("html")).to_have_attribute("lang", locale)
        expect(report.locator("#iveem-report tbody tr")).to_have_count(2)
        expect(report.locator("#iveem-report h2").first).to_have_text(
            "1. Method and scope" if locale == "en-GB" else "1. المنهج والنطاق")
        expect(report.locator("#iveem-report")).to_contain_text("IVEEM = (CP + FF + BSOF + DEXT) / 4")
        expect(report.locator("figure svg").first).to_contain_text(
            "Four dimensions" if locale == "en-GB" else "الأبعاد الأربعة")
        report.close()
        page.locator("#iveem-language-control summary").click()
        page.locator("#iveem-language-control select").select_option("pt-BR")
        page.locator("#ano-inicial").select_option("2023")
    page.locator("#ano-inicial").select_option("2006")
    page.locator("#territory-scope").select_option("parana")
    expect(page.locator("#pr-plot svg")).to_be_visible()
    capture(page, "parana-2006-2023")
    verify_switches(page, ["#pr-chart-status", "#pr-summary .period-coverage", "#pr-summary .period-stat"])
    page.goto(BASE+"/comparador/",wait_until="networkidle")
    page.locator("#compare-a").select_option("4100103")
    page.locator("#compare-b").select_option("4100202")
    page.locator("#compare-year").select_option("2023")
    expect(page.locator("#compare-table tr")).to_have_count(5)
    capture(page, "comparison-2023")
    verify_switches(page, ["#compare-reading .compare-summary p:last-child",
                           "#compare-reading [data-dimension=ff] p:first-of-type"])
    browser.close()

output = ROOT/"qa"/"i18n-runtime-report.json"
output.write_text(json.dumps({"locales":LOCALES,"states":REPORT},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("Saved review candidates:", output, flush=True)
