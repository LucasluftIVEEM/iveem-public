"""Testes de tradução das sete seções, do filtro fiscal e das respostas especializadas."""
import sys
from playwright.sync_api import sync_playwright

languages = "pt-BR pt-PT en-US en-GB es fr zh id ar hi bn ur".split()
sections = "reproducao base marie laboratorio fiscal similaridade boletim".split()
url = "http://127.0.0.1:8765/" + ("caderno-teste.html" if "--portatil" in sys.argv else "analises/")
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    context = browser.new_context(viewport={"width": 360, "height": 812}, locale="pt-BR", reduced_motion="reduce")
    errors = []
    page = context.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url, wait_until="networkidle")
    page.wait_for_selector("#app")
    page.evaluate("""() => {
      window.expected = {};
      for(const section of document.querySelectorAll("#app > section")){
        const elements = [...section.querySelectorAll("h2, .intro, .over, button, summary")].filter(e=>!e.closest('[translate=no]'));
        expected[section.id] = elements.map(e=>[e,e.textContent]);
      }
      window.switchLanguage=lang=>{
        const select=document.querySelector("#iveem-language-control select");
        select.value=lang;
        select.dispatchEvent(new Event("change"));
      };
      window.testStatic=lang=>Object.entries(expected).flatMap(([id,els])=>els
        .filter(([el,source])=>el.isConnected&&el.textContent!==IVEEM_LANGUAGE.translateText(source,lang))
        .map(([el,source])=>[id,source,el.textContent]));
    }""")
    failures = []
    for lang in languages + ["pt-BR"]:
        page.evaluate("switchLanguage", lang)
        page.wait_for_function("l=>IVEEM_LANGUAGE.locale===l && document.documentElement.lang===l", arg=lang)
        page.wait_for_timeout(150)
        assert page.locator("#answer-language").input_value() == lang
        assert page.locator("#answers details").count() == 9
        assert "20260813" in page.locator("#answers details").last.text_content()
        assert (page.evaluate("getComputedStyle(document.querySelector('main')).direction") == "rtl") == (lang in ("ar", "ur"))
        for section in sections:
            page.evaluate("s=>location.hash=s", section)
            page.wait_for_selector("#" + section)
            if section == "fiscal":
                page.wait_for_selector("#ledger")
                for city, year in (("4112702", "2016"), ("4106902", "2023")):
                    page.evaluate("""([city,year])=>{
                      document.querySelector('#city').value=city;
                      const el=document.querySelector('#year');el.value=year;el.dispatchEvent(new Event('change'));
                    }""", [city, year])
                    page.wait_for_selector("#ledger")
                    page.wait_for_timeout(120)
                    bad = page.evaluate(r"""lang=>{
                      const selector='#thresholds-output,#fiscal-notes,#reconciliation,#source-status,#composition,#account-count,#breakdown,#account-table thead,#fiscal-summary,#stage,#origin,#yearly';
                      const wrong=[];
                      for(const el of document.querySelectorAll(selector)){
                        const walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
                        while(walker.nextNode()){
                          const n=walker.currentNode, val=n.nodeValue, raw=IVEEM_LANGUAGE.sourceText(n);
                          if(n.parentElement.closest('[translate=no]'))continue;
                          if(val!==IVEEM_LANGUAGE.translateText(raw,lang)||/\{\d+\}|⁇/.test(val))wrong.push([raw,val]);
                        }
                      }
                      return wrong;
                    }""", lang)
                    if bad:
                        failures.append([lang, city, bad[:2]])
                page.fill("#account-search", "zzz404")
                page.wait_for_function("""l=>document.querySelector('#account-table').textContent.trim()===
                   IVEEM_LANGUAGE.translateText('Nenhuma conta disponível para esta seleção.',l)""", arg=lang, timeout=4000)
                page.fill("#account-search", "")
            overflow = page.evaluate("document.documentElement.scrollWidth-innerWidth")
            if overflow > 1:
                failures.append([lang, section, overflow])
        bad = page.evaluate("testStatic", lang)
        if bad:
            failures.append([lang, bad[:2]])
        print(lang, "seções", len(sections), "falhas acumuladas", len(failures))
    browser.close()
    assert not errors, errors[:3]
    assert not failures, failures[:5]
