"""Gera a versão de leitura a partir dos estudos em Markdown. Imprime PDF se solicitado."""

from pathlib import Path
import sys, os, re
import markdown

base = Path(__file__).resolve().parents[2]
folder = base / "ciencia"
names = [next(folder.glob(f"{j:02}-*.md")) for j in range(1, 9)] + [
    folder / "protocolo.md",
    folder / "09-bootstrap.md",
]
intro = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>IVEEM Paraná · Oito estudos e testes da versão 0.4.0</title>
<link rel="canonical" href="https://iveem.com.br/ciencia/relatorio.html">
<style>
*{box-sizing:border-box}body{background:#edf4f8;color:#17324b;font:17px/1.6 system-ui, sans-serif;margin:0}main{max-width:920px;margin:30px auto}header,section{background:white;padding:clamp(20px,5vw,50px);margin-bottom:20px;border-radius:14px;overflow-wrap:anywhere}
header{border-top:8px solid #087269}a{color:#0f568a;text-underline-offset:.2em}
h1,h2,h3{line-height:1.18;letter-spacing:-.025em;color:#0b2e4d;margin:1.1em 0 .55em}h1{font-size:clamp(32px,6vw,52px);margin-top:.55em}h2{font-size:1.7em;margin-top:.35em}h3{color:#006760;font-size:1.18em}small{color:#126762;font-weight:750;letter-spacing:.09em}p,ul,ol{margin:.9em 0}li+li{margin-top:.45em}ul,ol{padding-inline-start:1.35em}
.summary{background:#e9f7f4;border-inline-start:4px solid #12736a;padding:12px 18px}.summary p{margin:.45em 0}.small{font-size:.91em;color:#466177}
table{width:100%;border-collapse:collapse;font-size:.92em;line-height:1.35}th{background:#103c60;color:white}td,th{padding:9px 8px}tr:nth-child(odd){background:#eef5fa}td,th{text-align:right;border-bottom:1px solid #d3e1ed}td:first-child,th:first-child{text-align:left}
@media(max-width:560px){table{font-size:.78em}td,th{padding:7px 4px}section,header{padding:18px}main{margin:0}h2{font-size:1.4em}}
@media print{@page{size:A4;margin:19mm 17mm 20mm}body{font:10.2pt/1.42 Arial,sans-serif;background:white;print-color-adjust:exact;-webkit-print-color-adjust:exact}main{margin:0}header,section{padding:0;border:0;margin:0}section{break-before:page}h1{font-size:32pt}h2{font-size:19pt}h3{font-size:13pt}h2,h3{break-after:avoid}p,table,li{break-inside:avoid}a{text-decoration:none}.back{display:none}th,td{padding:5pt}#etapa1,#bootstrap-reproducao{font-size:9.6pt;line-height:1.33}#etapa1 p,#bootstrap-reproducao p{margin:.63em 0}#bootstrap-reproducao h2{font-size:16pt}#bootstrap-reproducao td,#bootstrap-reproducao th{padding:4pt}#etapa1 h3:nth-of-type(2){break-before:page}}
</style></head><body><main><header>
<small>IVEEM PARANÁ &nbsp; / &nbsp; PESQUISA ECONÔMICA MUNICIPAL</small>
<h1>O que os dados permitem concluir?</h1>
<p class="small">Oito estudos e testes · Portal 0.4.0 · Revisão de 28 de dezembro de 2026<br>Pesquisa original de Lucas Luft · Ciências Econômicas · UEPG</p>
<div class="summary">
<p><strong>7.179 de 7.179 índices completos reproduzidos.</strong> A conferência partiu de agregados. As três lacunas de 2008 permanecem. A Tabela 11 foi confirmada nos seis testes com a ordem histórica das microrregiões.</p>
<p><strong>O resultado externo contraria a hipótese principal.</strong> Em 2019–20, maior IVEEM acompanhou menor perda de PIB nominal. A associação com a perda populacional em 2010–22 tem sentido oposto.</p>
<p><strong>Não foi demonstrado ganho de previsão.</strong> Os 3.106 casos de teste também não autorizam concluir que o índice cause mudanças na atividade econômica.</p>
</div>
<h3>Guia de leitura</h3>
<ul>"""
parts = []
for j, p in enumerate(names, 1):
    src = p.read_text()
    anchor = "bootstrap-reproducao" if p.name == "09-bootstrap.md" else f"etapa{j}"
    title = src.splitlines()[0][2:]
    intro += f'<li><a href="#{anchor}">{title}</a></li>'
    raw = markdown.markdown(src, extensions=["tables"])
    for tag in ("h2", "h1"):
        raw = raw.replace(tag + ">", "h" + str(int(tag[-1]) + 1) + ">")
    raw = raw.replace('href="protocolo.md"', 'href="#etapa9"')
    raw = raw.replace('href="09-bootstrap.md"', 'href="#bootstrap-reproducao"')
    parts.append(
        f'<section id="{anchor}"><small>IVEEM &nbsp; / &nbsp; {"ESTUDO "+str(j).zfill(2) if j<=8 else "APÊNDICE"}</small>'
        + raw
        + '<p class="back"><a href="#top">Voltar ao sumário</a> · <a href="./">Abrir o painel</a></p></section>'
    )
intro = (
    intro.replace("<header>", '<header id="top">')
    + """</ul>
<p class="small">A série de referência é 2026.12.22-r13-recup.1. O trabalho técnico de reimplementação e os experimentos desta edição são complementares à monografia. Consulte os dados e os programas no <a href="https://github.com/LucasluftIVEEM/iveem-public/tree/main/qa/ciencia">GitHub</a> e o <a href="https://iveem.com.br/ciencia/">painel de Ciência e modelos</a>.</p></header>"""
)
content = intro + "\n".join(parts) + "</main></body></html>\n"
(folder / "relatorio.html").write_text(content)
if len(sys.argv) > 1:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        b = pw.chromium.launch(
            **(
                {"executable_path": os.environ["CHROME"]}
                if "CHROME" in os.environ
                else {}
            )
        )
        page = b.new_page()
        page.set_content(
            content.replace(
                "<head>",
                '<head><base href="https://iveem.com.br/ciencia/relatorio.html">',
            )
        )
        for width in (320, 360, 1366):
            page.set_viewport_size(dict(width=width, height=800))
            assert page.evaluate("innerWidth>=document.documentElement.scrollWidth")
        page.pdf(
            path=sys.argv[1],
            format="A4",
            prefer_css_page_size=True,
            print_background=True,
            tagged=True,
            outline=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template='<div style="width:100%;margin:0 17mm;font-size:9px;color:#416078;display:flex;justify-content:space-between;border-top:1px solid #c6dbe2;padding-top:7px"><span>IVEEM PARANÁ &nbsp; · &nbsp; PESQUISA E TESTES &nbsp; / &nbsp; 28 DEZ 2026</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
        )
        b.close()
