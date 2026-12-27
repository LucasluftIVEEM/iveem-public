"""Complemento do axe para rótulos curtos, tabela e ajuda ocultada por sugestões."""

import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

base = os.environ.get("BASE_URL", "http://127.0.0.1:8765/").rstrip("/")
check = """()=> {
const all={};
const rgb=s=>s.match(/[.\\d]+/g).map(Number);
const lum=s=>rgb(s).slice(0,3).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((y,x,i)=>y+x*[.2126,.7152,.0722][i],0);
for(const el of document.querySelectorAll("td:nth-child(6),svg text,#municipio-busca-ajuda .abbr-text")){
 if(!el.getClientRects().length||!el.textContent.trim())continue;
 let parent=el;
 while(parent&&rgb(getComputedStyle(parent).backgroundColor)[3]===0)parent=parent.parentElement;
 const bg=parent?getComputedStyle(parent).backgroundColor:"rgb(255,255,255)";
 const fg=el.tagName==="text"?getComputedStyle(el).fill:getComputedStyle(el).color;
 const a=lum(bg),b=lum(fg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
 const k=el.tagName+":"+fg+" / "+bg;
 if(!all[k])all[k]={n:0,ratio};
 all[k].n++;
}
return all;
}"""
out = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(
        **({"executable_path": os.environ["CHROME"]} if "CHROME" in os.environ else {})
    )
    for theme in ("light", "gray", "black"):
        p = b.new_page(viewport=dict(width=390, height=844), locale="pt-BR")
        p.goto(base + "/consulta/?municipio=4107553&inicio=2008&fim=2008#resultados")
        p.wait_for_function(
            "document.querySelector('#data-load-status').textContent.includes('7.182')"
        )
        if theme != "light":
            p.evaluate("s=>document.documentElement.dataset.theme=s", theme)
        p.wait_for_timeout(400)
        out[theme] = p.evaluate(check)
        p.close()
    b.close()
print(out)
Path(sys.argv[1]).write_text(json.dumps(out, indent=2) + "\n")
assert all(s and min(v["ratio"] for v in s.values()) >= 4.5 for s in out.values())
