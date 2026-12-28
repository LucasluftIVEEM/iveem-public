"""Notifica páginas canônicas públicas após conferir a versão publicada.
A chave IndexNow é pública por definição do protocolo; não é uma credencial privada.
HTTP 200/202 confirma recebimento, não indexação.
"""
import hashlib
import json
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
HOST = "iveem.com.br"
BASE = "https://" + HOST + "/"
KEY = "3ec5ae14101843f38af39f1bc76661ed"
KEY_FILE = KEY + ".txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
USER_AGENT = "IVEEM-IndexNow/1.0"
# Apenas páginas canônicas são notificadas; arquivos de dados e âncoras não são enviados.
FILES = {"boletim-semanal/destaque.js": "boletim-semanal/destaque.js", "boletim-semanal/idiomas.js": "boletim-semanal/idiomas.js",
         "boletim-semanal/index.html": "boletim-semanal/", "boletim-semanal/001/index.html": "boletim-semanal/001/",
         "ciencia/relatorio.html": "ciencia/relatorio.html", "ciencia/09-rechecagem.json": "ciencia/09-rechecagem.json",
         "ciencia/index.html": "ciencia/", "ciencia/ciencia.js": "ciencia/ciencia.js", "analises/index.html": "analises/", "data/receitas/manifesto.json": "data/receitas/manifesto.json", "index.html": "", "consulta/index.html": "consulta/", "assets/site-routes.js": "assets/site-routes.js", "assets/portal-multipagina.css": "assets/portal-multipagina.css", "portal.js": "portal.js", "assets/glossario.js": "assets/glossario.js",
         "release.json": "release.json", "sitemap.xml": "sitemap.xml",
         "assets/favicon.png": "assets/favicon.png", "favicon.ico": "favicon.ico", "robots.txt": "robots.txt",
         "licenca-dados-v1.html": "licenca-dados-v1.html", KEY_FILE: KEY_FILE}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def get(path):
    request = Request(BASE + path, headers={"User-Agent": USER_AGENT,
                                           "Cache-Control": "no-cache"})
    with urlopen(request, timeout=15) as response:
        if response.status != 200 or response.geturl() != BASE + path:
            raise RuntimeError("URL inesperada ou indisponível: " + path)
        return response.read()

def wait_for_publication():
    if (ROOT / KEY_FILE).read_text(encoding="utf-8") != KEY:
        raise RuntimeError("Arquivo de chave inválido no repositório")
    expected = {local: digest((ROOT / local).read_bytes()) for local in FILES}
    deadline = time.monotonic() + 540
    while True:
        try:
            changed = [local for local, remote in FILES.items()
                       if digest(get(remote)) != expected[local]]
            if not changed:
                print("Versão pública e chave confirmadas.", flush=True)
                return
            print("Publicação ainda divergente: " + ", ".join(changed), flush=True)
        except (HTTPError, URLError, TimeoutError, RuntimeError) as exc:
            print("Publicação ainda não confirmada:", exc, flush=True)
        if time.monotonic() >= deadline:
            raise RuntimeError("Publicação não confirmada; nenhuma URL foi enviada.")
        time.sleep(15)

def submit():
    body = json.dumps({"host": HOST, "key": KEY,
                       "keyLocation": BASE + KEY_FILE,
                       "urlList": [BASE, BASE + "consulta/", BASE + "analises/", BASE + "ciencia/", BASE + "boletim-semanal/"]}).encode("utf-8")
    request = Request(ENDPOINT, data=body, method="POST",
                      headers={"Content-Type": "application/json; charset=utf-8",
                               "User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=30) as response:
            code = response.status
    except HTTPError as exc:
        print("IndexNow HTTP", exc.code, flush=True)
        if exc.code == 429:
            print("Limite de envios; não repetir automaticamente. Retry-After:",
                  exc.headers.get("Retry-After", "não informado"), flush=True)
        raise
    if code not in (200, 202):
        raise RuntimeError(f"Resposta IndexNow inesperada: HTTP {code}")
    print(f"IndexNow HTTP {code}: URL recebida; indexação não garantida.", flush=True)

if __name__ == "__main__":
    wait_for_publication()
    submit()
