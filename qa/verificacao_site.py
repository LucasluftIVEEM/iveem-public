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
    chamadas = []

    def impedir(route):
        chamadas.append("consulta")
        route.abort()

    page.route("https://raw.githubusercontent.com/**", impedir)
    page.goto(url + "/verificacao/#M044", wait_until="networkidle")
    assert chamadas == []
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
            expect(page.locator("#openYear h3")).to_have_text(
                str(dados["em_curso"]["ano"])
            )
            expect(page.locator("#openYear .item")).to_have_count(2)
            expect(page.locator("#scenarios a")).to_have_count(2)
            expect(page.locator("#employmentAudit a").first).to_have_attribute(
                "href", "rais.json"
            )
            expect(page.locator("#place option")).to_have_count(399)
            page.locator("#place").select_option("4116000")
            expect(page.locator("#origins .hold")).to_have_count(2)
            page.locator("#place").select_option("4123824")
            expect(page.locator("#origins .hold")).to_have_count(1)
            for c, origens in [
                ("4108908", ["PIT/TCE-PR", "PIT/TCE-PR"]),
                ("4115903", ["RREO", "PIT/TCE-PR"]),
                ("4118204", ["DCA", "RREO"]),
            ]:
                page.locator("#place").select_option(c)
                expect(page.locator("#origins .hold")).to_have_count(0)
                for j, src in enumerate(origens):
                    expect(page.locator("#origins strong").nth(j)).to_contain_text(src)
            expect(page.locator("#reports article").first).to_contain_text(
                "DCA 392 · RREO 6 · PIT/TCE-PR 1"
            )
            expect(page.locator("#reports article").nth(1)).to_contain_text(
                "DCA 383 · RREO 10 · PIT/TCE-PR 6"
            )
            for seletor in [
                "#scenarios p[data-i]",
                "#employmentAudit [data-i=stock]",
                "#employmentAudit [data-i=bridge]",
                "#decisions [data-i=choice]",
            ]:
                paragrafo = page.locator(seletor).inner_text()
                assert len(paragrafo) > 30
                if not lang.startswith("pt"):
                    assert not paragrafo.startswith(
                        (
                            "Testamos",
                            "Os totais",
                            "Consulte a fonte",
                            "Para comparar 2023 e 2024",
                        )
                    )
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
    assert chamadas == ["consulta"]
    page.locator("#latest").click()
    expect(page.locator("#status")).to_contain_text("salvo")
    expect(page.locator("#reports article")).to_have_count(len(dados["anos"]))
    page.unroute("https://raw.githubusercontent.com/**")

    def receive(route):
        route.fulfill(json=amostra, headers={"Access-Control-Allow-Origin": "*"})

    amostra = json.loads(json.dumps(dados))
    fiscal = amostra["anos"][0]["fontes"]["FINBRA/Siconfi"]
    for k in ("lacunas_dca", "lacunas_rreo"):
        fiscal.pop(k)
    page.route("https://raw.githubusercontent.com/**", receive)
    page.locator("#latest").click()
    expect(page.locator("#status")).to_contain_text("GitHub ·")
    expect(page.locator("#reports article").first).to_contain_text("Guairaçá")
    page.locator("#latest").click()
    expect(page.locator("#status")).to_contain_text("IVEEM ·")
    fiscal["sha256"] = "0" * 64
    page.locator("#latest").click()
    expect(page.locator("#status")).to_contain_text("GitHub ·")
    expect(page.locator("#reports article").first.locator("details")).to_have_count(0)
    page.locator("#latest").click()
    amostra["verificado_utc"] = "2025-01-01T00:00:00Z"
    page.locator("#latest").click()
    expect(page.locator("#status")).to_contain_text("anterior")
    amostra["publicacao_autorizada"] = True
    amostra["verificado_utc"] = dados["verificado_utc"]
    page.locator("#latest").click()
    expect(page.locator("#status")).to_contain_text("salvo")
    amostra = json.loads(json.dumps(dados))
    page.goto(url + "/verificacao/?test=automatico#fontes", wait_until="networkidle")
    expect(page.locator("#status")).to_contain_text("GitHub ·")
    # Simular a primeira tentativa do exercício seguinte, sem escores fictícios.
    page.locator("#latest").click()
    ano = amostra["em_curso"]["ano"]
    amostra["anos"].append(
        dict(
            ano=ano,
            situacao="incompleto",
            fontes={k: dict(estado="pendente") for k in amostra["anos"][0]["fontes"]},
        )
    )
    amostra["em_curso"].update(
        ano=ano + 1,
        data_local=f"{ano+1}-01-05",
        primeira_tentativa=f"{ano+2}-01-05",
        BCB=dict(estado="sem_confirmacao"),
    )
    amostra["em_curso"]["Comex Stat"] = dict(estado="sem_confirmacao")
    amostra["verificado_utc"] = f"{ano+1}-01-05T14:13:00+00:00"
    page.locator("#latest").click()
    expect(page.locator("#reports article")).to_have_count(len(dados["anos"]) + 1)
    expect(page.locator("#openYear h3")).to_have_text(str(ano + 1))
    expect(page.locator("#reports article").last.locator("h3")).to_have_text(str(ano))
    page.locator("#latest").click()
    amostra["anos"][-1].update(
        situacao="intervalo",
        fontes={
            k: dict(estado="conferida", municipios=399)
            for k in amostra["anos"][0]["fontes"]
        },
        teste_parcial=dict(
            municipios=399,
            estado="ensaio_dca",
            sha256="d" * 64,
            publicacao_autorizada=False,
        ),
    )
    amostra["anos"][-1]["fontes"]["FINBRA/Siconfi"].update(
        estado="preliminar", rreo=399
    )
    page.locator("#latest").click()
    expect(page.locator("#reports article").last).to_contain_text("Falta ano anterior")
    expect(page.locator("#reports article").last.locator(".note")).to_contain_text(
        "399/399"
    )
    page.locator("#latest").click()
    amostra["anos"][-1]["teste_parcial"]["publicacao_autorizada"] = True
    page.locator("#latest").click()
    expect(page.locator("#status")).to_contain_text("salvo")
    amostra = json.loads(json.dumps(dados))
    page.route(
        "**/conciliacao/decisoes.csv", lambda route: route.fulfill(body="alterado")
    )
    page.goto(url + "/verificacao/?test=csv#fontes", wait_until="networkidle")
    expect(page.locator("#choiceFailed")).to_be_visible()
    expect(page.locator("#lookup")).to_be_hidden()
    expect(page.locator("#reports article")).to_have_count(2)
    page.unroute("**/conciliacao/decisoes.csv")
    page.route("**/verificacao/fontes.json", lambda route: route.fulfill(json={}))
    page.goto(url + "/verificacao/?test=fonte#M044", wait_until="networkidle")
    expect(page.locator("#entry-M044[open]")).to_be_visible()
    page.locator("#tabData").click()
    expect(page.locator("#problem")).to_be_visible()
    page.unroute("**/verificacao/fontes.json")
    page.route("**/verificacao/marie.json", lambda route: route.abort())
    page.goto(url + "/verificacao/?test=marie#fontes", wait_until="networkidle")
    expect(page.locator("#reports article")).to_have_count(len(dados["anos"]))
    page.locator("#tabMarie").click()
    expect(page.locator("#problem")).to_be_visible()
    assert not errors, errors
    b.close()
print(
    "Busca, quatro correções, links, retorno ao arquivo salvo, contingência e transição do ano em curso aprovados."
)
