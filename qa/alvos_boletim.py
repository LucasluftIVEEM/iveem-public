"""Verifica referências do boletim em Chromium com teclado, toque e mouse."""

import os, sys, json, threading
from functools import partial
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect

origin = os.getenv("BASE_URL")
if not origin:
    handler = partial(
        SimpleHTTPRequestHandler, directory=str(Path(__file__).resolve().parents[1])
    )
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}/"
url = origin.rstrip("/") + "/boletim-semanal/001/"
results = []
with sync_playwright() as pw:
    b = pw.chromium.launch(
        **({"executable_path": os.environ["CHROME"]} if "CHROME" in os.environ else {})
    )
    for w in [320, 360, 390, 768, 1024, 1366, 1440]:
        mobile = w < 500
        pg = b.new_page(
            locale="pt-BR",
            has_touch=mobile,
            is_mobile=mobile,
            viewport={"width": w, "height": 844},
        )
        pg.goto(url)
        btn = pg.locator('.ed-refs .abbr-help[data-term="IVEEM"]')
        docs = pg.locator('.ed-refs a[href="/dados/"]')
        expect(btn).to_be_visible()
        btn.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
        pg.evaluate("()=>document.fonts.ready")
        targets = pg.locator(
            '.ed-refs .abbr-help[data-term="IVEEM"],.ed-refs a[href="/dados/"]'
        ).evaluate_all(
            """els=>els.map(el=>{
            const r=el.getBoundingClientRect()
            return {largura:r.width,altura:r.height,centro_clicavel:el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}
        })"""
        )
        assert len(targets) == 2 and all(
            t["altura"] >= 24 and t["largura"] >= 24 and t["centro_clicavel"]
            for t in targets
        ), (w, targets)
        btn.tap() if mobile else btn.click()
        expect(pg.locator("#abbr-tooltip")).to_be_visible()
        pg.keyboard.press("Escape")
        expect(pg.locator("#abbr-tooltip")).to_be_hidden()
        btn.focus()
        btn.press("Enter")
        expect(pg.locator("#abbr-tooltip")).to_be_visible()
        pg.keyboard.press("Escape")
        pg.keyboard.press("Tab")
        expect(docs).to_be_focused()
        overflow = pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        assert overflow <= 0, (w, overflow)
        results.append(
            dict(
                largura=w,
                toque_emulado=mobile,
                alvos=targets,
                teclado=True,
                excesso=overflow,
            )
        )
        pg.close()
    v = b.version
    b.close()
Path(sys.argv[1]).write_text(
    json.dumps(
        dict(pagina=url, chromium=v, ensaios=results), ensure_ascii=False, indent=2
    )
    + "\n"
)
print(len(results), "larguras conferidas.")
