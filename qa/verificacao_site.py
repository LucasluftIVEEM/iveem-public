"""Verificação da busca, das fichas e da cobertura exibida. Servir antes na porta 8765."""

import os
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
url = os.getenv("IVEEM_ORIGIN", "http://127.0.0.1:8765")
dados = json.loads((root / "verificacao/fontes.json").read_bytes())
langs = "pt-BR pt-PT en-US en-GB es fr zh hi ar bn id ur".split()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv("CHROME") or None)
    errors = []
    page = b.new_page(locale="pt-BR", reduced_motion="reduce")
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url + "/verificacao/#M044", wait_until="networkidle")
    expect(page.locator("details[open]")).to_have_id("entry-M044")
    expect(page.locator(".note").first).to_be_attached()
    expect(page.locator("#entry-M044 .inside p").first).to_contain_text("nula")
    page.locator("#changed").check()
    assert page.locator("#results details").count() == 4
    page.locator("#term").fill("M039")
    assert page.locator("#results details").count() == 1
    page.locator("#find button").click()
    expect(page.locator("#results details")).to_have_count(10)
    page.locator("#next").click()
    expect(page.locator("#pages")).to_have_text("2 / 36")
    page.locator("#prev").click()
    page.locator("#term").fill("receita tributaria")
    assert page.locator("#results details").count() > 0
    page.locator("#term").fill("ID-NAO-ENCONTRADO")
    assert page.locator("#results details").count() == 0
    page.locator("#find button").click()
    for width in (320, 360, 1360):
        page.set_viewport_size({"width": width, "height": 840})
        for lang in langs:
            page.locator("#iveem-language-control select").select_option(
                lang, force=True
            )
            page.locator("#tabMarie").click()
            page.locator("#term").fill("M164")
            page.locator("#entry-M164 summary").click()
            expect(page.locator("#entry-M164 .note p")).to_be_visible()
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth+1"
            ), (width, lang, "marie")
            page.locator("#tabData").click()
            expect(page.locator("#reports article")).to_have_count(len(dados["anos"]))
            for card in page.locator("#reports details summary").all():
                card.click()
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth+1"
            ), (width, lang, "dados")
            assert page.locator("#reports .item").count() == len(dados["anos"]) * 5
            page.locator("#tabMarie").click()
            page.locator("#find button").click()
        print(width, len(langs), "idiomas, duas seções", flush=True)
    page.locator("#tabData").click()
    page.locator("#iveem-language-control select").select_option("pt-BR", force=True)
    page.route("https://raw.githubusercontent.com/**", lambda route: route.abort())
    page.locator("#latest").click()
    expect(page.locator("#status")).to_contain_text("salvo")
    expect(page.locator("#reports article")).to_have_count(len(dados["anos"]))
    assert not errors, errors
    b.close()
print("Busca, 4 correções, página, link direto e contingência aprovados.")
