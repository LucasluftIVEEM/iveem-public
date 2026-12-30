"""Compara, no portal em produção, todas as respostas de fonte com a edição arquivada."""

import csv
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import os
import sys

raiz = Path(sys.argv[1])
with (raiz / "decisoes.csv").open(encoding="utf-8-sig") as f:
    registros = list(csv.DictReader(f, delimiter=";"))
origens = dict(tce="PIT/TCE-PR", rreo="RREO ajustado", dca="DCA")
esperado = {
    (r["codigo_ibge"], r["ano"]): (
        origens[r["origem"]],
        r["liquida_nao_calculavel"] == "1",
    )
    for r in registros
}
assert len(esperado) == 798
with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=os.getenv("CHROME", "/usr/bin/chromium")
    )
    page = browser.new_page(
        locale="pt-BR", viewport={"width": 375, "height": 812}, reduced_motion="reduce"
    )
    erros = []
    page.on("pageerror", lambda exc: erros.append(str(exc)))
    page.goto("https://iveem.com.br/verificacao/#fontes", wait_until="networkidle")
    expect(page.locator("#latest")).to_be_enabled(timeout=25000)
    expect(page.locator("#place option")).to_have_count(399)
    casos = page.locator("#place").evaluate(
        """(sel)=>{
        const out=[];
        for(const op of sel.options){
          sel.value=op.value;
          sel.dispatchEvent(new Event('change',{bubbles:true}));
          for(const row of document.querySelectorAll('#origins div')){
            out.push([op.value,row.querySelector('bdi').textContent,row.querySelector('strong').textContent,!!row.querySelector('.hold')]);
          }
        }
        return out;
    }"""
    )
    observado = {(c, y): (o, a) for c, y, o, a in casos}
    assert len(casos) == 798 and observado == esperado and not erros
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    print(
        json.dumps(
            dict(
                url=page.url,
                chromium=browser.version,
                idioma="pt-BR",
                largura=375,
                municipios=399,
                registros=len(casos),
                avisos=sum(a for c, y, o, a in casos),
                diferencas=0,
                erros_javascript=erros,
            ),
            ensure_ascii=False,
            indent=2,
        )
    )
    browser.close()
