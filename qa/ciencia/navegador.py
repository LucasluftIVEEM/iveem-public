"""Medições no Chromium. Perfil móvel emulado, sem inferir desempenho de telefones."""

from playwright.sync_api import sync_playwright, expect
from pathlib import Path
import os, json, sys

base = os.environ.get("BASE_URL", "http://127.0.0.1:8765/").rstrip("/") + "/"
axe = os.environ.get("AXE_JS", "/tmp/iveem-axe/node_modules/axe-core/axe.min.js")
out = Path(sys.argv[1])
langs = "pt-BR pt-PT en-US en-GB es fr zh hi ar bn id ur".split()
results = {
    "origem": "local" if "127.0.0.1" in base else base,
    "perfis": [],
    "idiomas": [],
}


def audit(page):
    page.add_script_tag(path=axe)
    stats = page.evaluate(
        """async()=>{let a=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
    return {versao:a.testEngine.version,aprovados:a.passes.length,pendentes:a.incomplete.map(r=>[r.id,r.nodes.length]),violacoes:a.violations.map(r=>[r.id,r.nodes.slice(0,4).map(n=>[n.target,n.failureSummary])])}}"""
    )
    if stats["violacoes"]:
        print(stats["violacoes"], flush=True)
    return stats


with sync_playwright() as pw:
    args = {"executable_path": os.environ["CHROME"]} if "CHROME" in os.environ else {}
    b = pw.chromium.launch(**args)
    results["chromium"] = b.version
    errors = []
    for w, h in [(1366, 768), (360, 800), (320, 640)]:
        samples = []
        for trial in range(3):
            context = b.new_context(
                viewport={"width": w, "height": h},
                is_mobile=w < 500,
                has_touch=w < 500,
                locale="pt-BR",
                reduced_motion="reduce",
            )
            page = context.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(base + "ciencia/", wait_until="load")
            expect(page.locator("#near .peer")).to_have_count(6, timeout=30000)
            page.wait_for_timeout(350)
            measurements = page.evaluate(
                """()=>{let n=performance.getEntriesByType('navigation')[0];return {dom_ms:n.domContentLoadedEventEnd,load_ms:n.loadEventEnd,fcp_ms:performance.getEntriesByName('first-contentful-paint')[0]?.startTime??null,bytes:n.transferSize+performance.getEntriesByType('resource').reduce((a,b)=>a+b.transferSize,0),excesso:document.documentElement.scrollWidth-document.documentElement.clientWidth}}"""
            )
            samples.append(measurements)
            if trial < 2:
                context.close()
        page.keyboard.press("Tab")
        expect(page.locator(".skip")).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.locator("#main")).to_be_focused()
        page.locator("#city").select_option("4106902")
        page.locator("#mode").select_option("sector")
        expect(page.locator(".peer").first).to_contain_text("Curitiba")
        assert len(set(page.locator(".peer h3").all_text_contents())) == 6
        with page.expect_download() as file:
            page.locator("#measure").click()
        snapshot = json.loads(Path(file.value.path()).read_bytes())
        assert (
            snapshot["largura"] == w and snapshot["excesso_horizontal_px"] == 0
        ), snapshot
        results["perfis"].append(
            dict(
                largura=w,
                altura=h,
                movel_emulado=w < 500,
                amostras=samples,
                axe=audit(page),
                medicao=snapshot,
            )
        )
        print(w, samples, flush=True)
        page.locator("#open-lab").click()
        expect(page.locator("#lab-body")).to_be_visible(timeout=25000)
        expect(page.locator("#place")).to_have_value("4106902")
        page.locator("#change-transfers").focus()
        page.keyboard.press("ArrowRight")
        with page.expect_download() as file:
            page.locator("#save").click()
        content = Path(file.value.path()).read_text()
        assert "4106902;2023;fiscal;transfers;BRL;1;" in content
        dff = float(content.splitlines()[5].split(";")[8])
        assert dff > 0
        page.locator("#clear").click()
        expect(page.locator("#change-transfers")).to_have_value("0")
        page.locator("#place").select_option("4109609")
        expect(page.locator("#save")).to_be_hidden()
        assert "municipio=4109609&ano=2023#fiscal" in page.locator(
            "#source"
        ).get_attribute("href")
        page.locator("#place").select_option("4107553")
        page.locator("#date").select_option("2008")
        with page.expect_download() as file:
            page.locator("#save").click()
        assert ";IVEEM;ponto;;NA;NA;NA;" in Path(file.value.path()).read_text()
        page.locator("#model").select_option("vab")
        page.locator("#change-farm").focus()
        page.keyboard.press("Home")
        expect(page.locator("#change-farm")).to_have_value("-50")
        with page.expect_download() as file:
            page.locator("#save").click()
        assert "4107553;2021;vab;farm;BRL;-50;" in Path(file.value.path()).read_text()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        if trial == 2:
            results["perfis"][-1]["axe_laboratorio"] = audit(page)
        assert not results["perfis"][-1]["axe_laboratorio"]["violacoes"]

        if w == 320:
            for lang in langs:
                page.locator("#iveem-language-control select").evaluate(
                    '(el,l)=>{el.value=l;el.dispatchEvent(new Event("change"))}', lang
                )
                page.wait_for_timeout(120)
                assert page.locator("html").get_attribute("lang") == lang, lang
                assert page.locator("main").get_attribute("dir") == (
                    "rtl" if lang in ("ar", "ur") else "ltr"
                )
                assert page.locator(".peer").count() == 6
                expect(page.locator("#change-farm")).to_have_value("-50")
                assert page.locator(".metric").count() == 5
                assert page.evaluate(
                    "Object.values(IVEEM_CIENCIA_I18N).every(r=>r.length===11&&r.every(v=>v.trim()))"
                )
                assert page.evaluate(
                    "Array.from(document.querySelectorAll('[data-key]')).every(n=>n.textContent.trim())"
                )
                assert page.evaluate(
                    "document.documentElement.scrollWidth<=innerWidth"
                ), lang
                results["idiomas"].append(lang)
                if lang == "ar":
                    results["axe_ar"] = audit(page)
            page.route(
                "**/ciencia/ibge.json",
                lambda r: r.fulfill(body="{}", content_type="application/json"),
            )
            page.reload()
            expect(page.locator('#state[data-key="error"]')).to_be_visible()
            expect(page.locator("#tools")).to_be_hidden()
        context.close()
    b.close()
results["erros"] = errors
out.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
assert not errors, errors
assert not results["axe_ar"]["violacoes"] and all(
    not s["axe"]["violacoes"] and all(t["excesso"] == 0 for t in s["amostras"])
    for s in results["perfis"]
)
