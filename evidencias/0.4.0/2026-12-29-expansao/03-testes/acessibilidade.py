"""Teste de acessibilidade no portal público. Requer Chromium, Playwright e axe-core."""

import json, os
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv("CHROME", "/usr/bin/chromium"))
    page = b.new_page(
        locale="pt-BR", reduced_motion="reduce", viewport={"width": 375, "height": 812}
    )
    page.goto("https://iveem.com.br/verificacao/#fontes", wait_until="networkidle")
    expect(page.locator("#latest")).to_be_enabled(timeout=25000)
    expect(page.locator("#reports article")).to_have_count(2)
    for s in page.locator("#reports summary").all():
        s.click()
    page.add_script_tag(
        path=os.getenv("AXE", "/tmp/iveem-axe/node_modules/axe-core/axe.min.js")
    )
    for w, lang in [(375, "pt-BR"), (320, "ar"), (1360, "en-GB")]:
        page.set_viewport_size({"width": w, "height": 812})
        page.locator("#iveem-language-control select").select_option(lang, force=True)
        expect(page.locator("#employmentAudit")).to_be_visible()
        page.evaluate("document.fonts.ready")
        report = page.evaluate(
            """async () => {
        const result=await axe.run(document,{runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa","best-practice"]}});
        const short = r => r.map(x=>({id:x.id,impact:x.impact,items:x.nodes.map(n=>n.target),help:x.helpUrl}));
        return {axe:axe.version,origem:location.href,lang:document.documentElement.lang,largura:innerWidth,transbordamento:document.documentElement.scrollWidth>innerWidth,aprovadas:result.passes.length,violacoes:short(result.violations),revisao:short(result.incomplete)};
        }"""
        )
        print(json.dumps(report, ensure_ascii=False), flush=True)
    b.close()
