"""Testa o roteamento das perguntas catalogadas no formulário real da Marie."""

import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
base = os.getenv("IVEEM_ORIGIN", "http://127.0.0.1:8765")
source = json.loads((ROOT / "verificacao/marie.json").read_bytes())
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("CHROME") or None)
    page = browser.new_page(locale="pt-BR", viewport={"width": 360, "height": 780})
    page.goto(base + "/consulta/", wait_until="networkidle")
    page.locator("#assistant-launch").click()
    for lang in [
        "pt-BR",
        "pt-PT",
        "en-US",
        "en-GB",
        "es",
        "fr",
        "zh",
        "hi",
        "ar",
        "bn",
        "id",
        "ur",
    ]:
        page.locator("#iveem-language-control select").select_option(lang, force=True)
        errors = page.evaluate(
            """([lang,data])=>{
          const el=s=>document.querySelector(s), errors=[];
          const tr=s=>window.IVEEM_LANGUAGE.translateText(s,lang);
          el('#assistant-reset').click();
          for(const [id,item] of Object.entries(data)){
            let q=item.pergunta,a=item.resposta;
            if(lang!=="pt-BR"){
              if(id.startsWith("faq-")){q=tr(q);a=tr(a);}
              else ({q,a}=window.IVEEM_MARIE_MATCHER.record(id,lang));
            }
            el('#assistant-input').value=q;
            el('#assistant-form').requestSubmit();
            const reply=el('#assistant-messages .bot:last-child');
            reply?.querySelector('button')?.click();
            const href=reply?.querySelector('a[href^="/verificacao/"]')?.getAttribute("href");
            if(href!=="/verificacao/#"+id||!reply.querySelector("p").textContent.startsWith(a))
              errors.push([id,href,reply?.querySelector("p")?.textContent.slice(0,70)]);
          }
          return errors;
        }""",
            [lang, source["itens"]],
        )
        print(lang, len(source["itens"]) - len(errors), errors[:4], flush=True)
        if errors:
            raise AssertionError(lang)
    browser.close()
