"""Compara os catálogos do boletim com a interface, os cálculos e a reversão de idioma."""

from pathlib import Path
import json, os, re, sys
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
base = os.getenv("BASE_URL", "http://127.0.0.1:8765/").rstrip("/")
langs = "pt-BR pt-PT en-US en-GB es fr zh hi ar bn id ur".split()


def read(name):
    data = (root / "boletim-semanal" / name).read_text(encoding="utf-8")
    assert " ".join(langs) in data
    rows = json.loads(data.split("const rows = ", 1)[1].split(";\n", 1)[0])
    assert len({r[0] for r in rows}) == len(rows)
    for r in rows:
        assert len(r) == len(langs)
        for value in r:
            assert value.strip()
            assert sorted(re.findall(r"[0-9]+", r[0])) == sorted(
                re.findall(r"[0-9]+", value)
            ), value
            for token in ("IVEEM", "UEPG", "IPCA-15", "PDF", "Focus", "%"):
                assert r[0].count(token) == value.count(token), (r[0], value)
    return {r[0]: dict(zip(langs, r, strict=True)) for r in rows}


cat = read("idiomas.js")
home = read("destaque.js")
assert len(cat) == 121 and len(home) == 3
report = dict(
    origem=base,
    opcoes=langs,
    chaves_boletim=len(cat),
    chaves_destaque=len(home),
    telas=[],
    erros=[],
    escopo="Destaque, apresentação, navegação e controles. Texto assinado e PDF em português do Brasil.",
)
paths = {
    "/": ["#home-bulletin-title", "#home-bulletin-summary", "#home-bulletin-link"],
    "/boletim-semanal/": [
        "#latest",
        ".bi-jump a.button",
        ".bi-motto",
        "#o-que-e",
        "#apresentacao",
        ".bi-commitments li:first-child",
        ".scientific-alert h3",
    ],
    "/boletim-semanal/001/": [
        ".boletim-hero h1",
        ".ed-language",
        "#ed-print",
        '.ed-toc a[href="#precos"]',
        ".cp-controls label",
        "#cp-status",
        ".ed-simulator h4",
        "#ed-reset",
        ".ed-simulator .ed-source",
    ],
}
with sync_playwright() as pw:
    b = pw.chromium.launch(
        **({"executable_path": os.environ["CHROME"]} if "CHROME" in os.environ else {})
    )
    report["chromium"] = b.version
    for width in [320, 1366]:
        for path, selectors in paths.items():
            ctx = b.new_context(
                viewport={"width": width, "height": 800},
                locale="pt-BR",
                is_mobile=width == 320,
                has_touch=width == 320,
                reduced_motion="reduce",
            )
            page = ctx.new_page()
            page.on("pageerror", lambda err: report["erros"].append(str(err)))
            page.goto(base + path, wait_until="load")
            issue = "001/" in path
            if issue:
                expect(page.locator("#cp-map path")).to_have_count(399, timeout=30000)
                page.locator("#cp-town").select_option("4106902")
                page.locator("#ed-food").fill("2")
            sources = {
                s: page.locator(s).first.text_content().strip() for s in selectors
            }
            lookup = home if path == "/" else cat
            for loc in langs[1:] + langs[:1]:
                page.locator("#iveem-language-control select").evaluate(
                    '(s,l)=>{s.value=l;s.dispatchEvent(new Event("change"))}', loc
                )
                expect(page.locator("html")).to_have_attribute("lang", loc)
                expect(page.locator("main")).to_have_attribute(
                    "dir", "rtl" if loc in ("ar", "ur") else "ltr"
                )
                page.wait_for_timeout(100)
                for sel, source in sources.items():
                    desired = lookup[source][loc]
                    actual = page.locator(sel).first.text_content().strip()
                    assert actual == desired, (path, loc, sel, actual, desired)
                translations = page.evaluate(
                    "keys=>keys.map(k=>window.IVEEM_LANGUAGE.translateText(k))",
                    list(lookup),
                )
                for key, val in zip(lookup, translations, strict=True):
                    assert val == lookup[key][loc], (loc, key, lookup[key][loc], val)
                if issue:
                    expect(page.locator("#cp-town")).to_have_value("4106902")
                    expect(page.locator("#cp-result")).to_contain_text("Curitiba")
                    expect(page.locator("#ed-food")).to_have_value("2")
                    out = page.locator("#ed-out").text_content()
                    assert (
                        "0,4000" in out
                        and cat["Diferença"][loc] in out
                        and cat["p.p."][loc] in out
                    ), (loc, out)
                    page.locator("#ed-food").fill("")
                    expect(page.locator("#ed-out")).to_have_text(
                        cat["Informe valores válidos."][loc]
                    )
                    page.locator("#ed-reset").click()
                    expect(page.locator("#ed-out")).to_contain_text("0,2350")
                    page.locator("#ed-food").fill("2")
                    assert page.locator("#cp-map path").count() == 399
                overflow = page.evaluate(
                    "document.documentElement.scrollWidth - innerWidth"
                )
                assert overflow <= 0, (path, width, loc, overflow)
                report["telas"].append(
                    dict(
                        pagina=path,
                        largura=width,
                        idioma=loc,
                        excesso=overflow,
                        seletores=len(selectors),
                        mapa_e_simulador=issue,
                    )
                )
            ctx.close()
            print(path, width, len(report["telas"]), flush=True)
    b.close()
assert len(report["telas"]) == 72 and not report["erros"], report["erros"]
Path(sys.argv[1]).write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
