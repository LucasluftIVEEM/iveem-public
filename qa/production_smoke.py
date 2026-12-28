"""Verifica a versão efetivamente servida por HTTPS, sem editar o domínio."""
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://iveem.com.br/"
expected = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))

def get(path):
    request = Request(BASE + path, headers={"User-Agent": "IVEEM-public-QA/1.0", "Cache-Control": "no-cache"})
    with urlopen(request, timeout=30) as response:
        assert response.status == 200, response.status
        final = urlsplit(response.geturl())
        assert final.scheme == "https" and final.hostname in {"iveem.com.br", "www.iveem.com.br"}, response.geturl()
        data = response.read(8_000_001)
        assert len(data) <= 8_000_000, "Resposta acima do limite esperado"
        print(path or "/", response.status, response.geturl(), len(data), "bytes")
        return data

html = get("").decode("utf-8")
assert 'id="home-map"' in html and 'id="municipio"' not in html, "Início deve apresentar o portal sem o painel de consulta"
consulta = get("consulta/").decode("utf-8")
assert 'id="municipio"' in consulta and 'id="data-load-status"' in consulta, "Consulta publicada não contém o painel esperado"
assert 'Portal v0.4.0' in html and 'Portal v0.4.0' in consulta
for path in ("metodologia/", "dados/", "comparador/", "boletim-semanal/", "perguntas/", "sobre/", "contato/", "privacidade/"):
    assert 'Portal v0.4.0' in get(path).decode("utf-8")
assert 'href="/analises/#fiscal"' in html and 'data-analise="fiscal"' in consulta
for route in ("boletim-semanal/", "boletim-semanal/001/"):
    assert get(route) == (ROOT / route / "index.html").read_bytes(), route
for path in ("ciencia/relatorio.html", "ciencia/relatorio-rev1.pdf", "ciencia/09-rechecagem.json"):
    assert get(path) == (ROOT / path).read_bytes(), path
assert 'id="modelos"' in get("ciencia/").decode("utf-8")
assert get("ciencia/ibge.json") == (ROOT / "ciencia/ibge.json").read_bytes()
assert get("ciencia/08-fluxos.json") == (ROOT / "ciencia/08-fluxos.json").read_bytes()
assert 'id="ledger"' in get("analises/").decode("utf-8")
assert get("data/receitas/manifesto.json") == (ROOT / "data/receitas/manifesto.json").read_bytes()
assert 'href="/assets/favicon.png"' in html, "Referência ao favicon PNG ausente"
favicon = get("assets/favicon.png")
assert favicon == (ROOT / "assets" / "favicon.png").read_bytes(), "Favicon publicado difere da versão do repositório"
assert favicon[:8] == b"\x89PNG\r\n\x1a\n" and int.from_bytes(favicon[16:20], "big") == int.from_bytes(favicon[20:24], "big") == 96
assert '"license": "https://iveem.com.br/licenca-dados-v1.html"' in html, "Licença dos dados ausente nos metadados públicos"
assert 'href="/favicon.ico"' in html, "Referência ao favicon alternativo ausente"
fallback = get("favicon.ico")
assert fallback == (ROOT / "favicon.ico").read_bytes()
assert fallback[:8] == bytes([0, 0, 1, 0, 1, 0, 96, 96]) and fallback[22:] == favicon
robots = get("robots.txt").decode("utf-8")
assert robots == "User-agent: *\nAllow: /\nSitemap: https://iveem.com.br/sitemap.xml\n", "Confira as permissões de rastreamento do favicon"
for agent in ("Googlebot", "Googlebot-Image/1.0"):
    request = Request(BASE + "assets/favicon.png", headers={"User-Agent": agent})
    with urlopen(request, timeout=30) as response:
        assert response.status == 200 and response.read() == favicon
manifest = json.loads(get("release.json"))
assert manifest["status"] == "released"
assert manifest["version"] == expected["version"], (manifest.get("version"), expected["version"])
assert manifest["file"] == "data/iveem.json"
assert manifest["sha256"] == expected["sha256"]
raw = get("data/iveem.json")
assert hashlib.sha256(raw).hexdigest() == manifest["sha256"]
rows = json.loads(raw)
assert len(rows) == 7182 and sum(r[6] is not None for r in rows) == 7179
assert len({(r[0], r[1]) for r in rows}) == 7182
geo = json.loads(get("assets/mapa-pr-2022.json"))
assert len(geo["features"]) == len({f["code"] for f in geo["features"]}) == 399
print("Produção: HTTPS, HTML, manifesto, dados e malha conferidos.", manifest["version"])
