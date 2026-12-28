import hashlib, json, time, subprocess, sys, datetime as dt
from pathlib import Path
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor

sha = subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
files = sorted(
    {
        s
        for s in subprocess.check_output(["git", "diff", "--name-only", "e8b97a5", sha])
        .decode()
        .splitlines()
        if not s.startswith(".github/") and Path(s).is_file()
    }
    | {s.split("  ", 1)[1] for s in Path("ciencia/SHA256SUMS").read_text().splitlines()}
    | {str(p) for p in Path("data/receitas").glob("*.json")}
)


def check(name):
    local = hashlib.sha256(Path(name).read_bytes()).hexdigest()
    url = "https://iveem.com.br/" + name.removesuffix("index.html")
    for trial in range(3):
        try:
            req = Request(
                url + ("?release=" + sha[:8] if trial > 0 else ""),
                headers={
                    "Cache-Control": "no-cache",
                    "User-Agent": "IVEEM-PublicCheck/0.4",
                },
            )
            with urlopen(req, timeout=20) as f:
                content = f.read()
                digest = hashlib.sha256(content).hexdigest()
                if digest != local:
                    raise ValueError("conteúdo diferente")
                return dict(
                    url=f.geturl(),
                    arquivo=name,
                    sha256=digest,
                    bytes=len(content),
                    http=f.status,
                    confere=True,
                )
        except Exception as e:
            reason = str(e)
            if trial < 2:
                time.sleep(1.5)
    print(name, reason, flush=True)
    return dict(url=url, arquivo=name, confere=False, motivo=reason)


with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(check, files))
d = dict(
    commit=sha,
    hora_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
    arquivos=len(results),
    iguais=sum(r["confere"] for r in results),
    resultados=results,
)
Path(__file__).with_name("publicacao-repetida.json").write_text(
    json.dumps(d, ensure_ascii=False, indent=2)
)
print(len(results), d["iguais"])
sys.exit(len(results) != d["iguais"])
