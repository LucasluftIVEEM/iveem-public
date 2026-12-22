"""Extrai apenas nomes/códigos IBGE e URLs de prefeituras da lista pública Integra Paraná.
Não coleta nomes de gestores, contatos, HTML bruto ou outros campos.
Não visita destinos; origem no catálogo estadual não certifica disponibilidade individual.
"""
import json, re, unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, urljoin
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
SOURCE="https://www.administracao.pr.gov.br/Pagina/Integra_Parana"
def norm(s):
    return re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",s.casefold()).encode("ascii","ignore").decode())
cities=json.loads(re.search(r"const cities = (\[[^\n]+?\]);",(ROOT/"index.html").read_text(encoding="utf-8")).group(1))
assert len(cities)==399
names={norm(name):code for code,name in cities}
assert len(names)==399
with urlopen(Request(SOURCE,headers={"User-Agent":"IVEEM-link-catalog/1.0"}),timeout=45) as r:
    assert r.status==200 and urlsplit(r.geturl()).hostname=="www.administracao.pr.gov.br"
    raw=r.read(12_000_001)
    assert len(raw)<=12_000_000
soup=BeautifulSoup(raw,"html.parser")
out={}
ambiguous=set()
for a in soup.find_all("a",href=True):
    if norm(a.get_text(" ",strip=True))!="sitedaprefeitura":
        continue
    code=None
    for parent in a.parents:
        matches={names[norm(t)] for t in parent.stripped_strings if norm(t) in names}
        if len(matches)==1:
            code=next(iter(matches));break
        if len(matches)>1:
            break
    if not code:
        continue
    u=urlsplit(urljoin(SOURCE,a["href"].strip()))
    host=u.hostname or ""
    if u.scheme not in ("http","https") or u.username or u.password or u.port not in (None,80,443):
        continue
    if not (host.endswith(".pr.gov.br") or host.endswith(".atende.net")):
        continue
    if any(x in host for x in ("camara","câmara")) or host.endswith(".leg.br"):
        continue
    # Exclude query strings and fragments; use the HTTPS URL from the source, or upgrade HTTP.
    url=urlunsplit(("https",host,u.path or "/","",""))
    if code in out and out[code]!=url:
        ambiguous.add(code)
    else:
        out[code]=url
for code in ambiguous:
    out.pop(code,None)
duplicates={u for u,n in Counter(out.values()).items() if n>1}
out={c:u for c,u in out.items() if u not in duplicates}
print("Quantidade de URLs únicas associadas:",len(out))
print("Ausentes:",[name for code,name in cities if code not in out])
assert len(out)>=250, "Estrutura da fonte mudou; não publicar extração incompleta automaticamente"
record={"source":SOURCE,"source_date":"2026-12-22","status":"listed_by_state_directory_not_individually_checked","urls":dict(sorted(out.items()))}
(ROOT/"qa"/"municipal-links-candidate.json").write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# Only public website addresses; no personal contact data.
for code,url in sorted(out.items()):
    print("MUNICIPAL_LINK "+code+" "+url)
