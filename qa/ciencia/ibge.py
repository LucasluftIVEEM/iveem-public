"""Extrai apenas agregados municipais do IBGE. Falha com códigos, anos ou valores faltantes."""

import json, sys, time, urllib.request as web
from reconstruir import cities, check, read, save, Path, OUT, sha

cache = Path(sys.argv[1])
cache.mkdir(parents=True, exist_ok=True)
sources = {}


def fetch(name, url):
    f = cache / (name + ".json")
    if not f.exists():
        for i in range(4):
            try:
                raw = web.urlopen(url, timeout=50).read()
                if not isinstance(json.loads(raw), list):
                    raise ValueError(name)
                f.write_bytes(raw)
                break
            except Exception:
                if i == 3:
                    raise
                time.sleep(2**i)
    rows = read(f)
    sources[name] = dict(
        url=url, sha256=sha(f.read_bytes()), linhas=len(rows) - int(name != "regioes")
    )
    print(name, len(rows), flush=True)
    return rows


codes = sorted(cities().values())
reg = {
    str(r["id"]): r
    for r in fetch(
        "regioes",
        "https://servicodados.ibge.gov.br/api/v1/localidades/estados/41/municipios",
    )
}
check(sorted(reg) == codes, "regiões")


def table(t, vars, years, name):
    period = str(years[0]) if len(years) == 1 else f"{years[0]}-{years[-1]}"
    url = f'https://apisidra.ibge.gov.br/values/t/{t}/n6/in%20n3%2041/v/{",".join(map(str,vars))}/p/{period}?formato=json'
    header, *rows = fetch(name, url)
    d = {}
    for r in rows:
        key = r["D1C"], int(r["D2C"]), int(r["D3C"])
        check(
            r["NC"] == "6"
            and key not in d
            and r["MN"]
            in (
                "Mil Reais",
                "Pessoas",
                "Quilômetros quadrados",
                "Habitante por quilômetro quadrado",
            ),
            r,
        )
        d[key] = float(r["V"])
    check(
        d.keys() == {(c, v, y) for c in codes for v in vars for y in years},
        ("cobertura", name),
    )
    return d


years = list(range(2006, 2024))
gdp = table(5938, [37], years, "pib")
pop = table(4714, [93, 6318, 614], [2022], "censo")
change = table(4709, [93, 5936], [2022], "variacao")
vab = table(5938, [498, 513, 517, 6575, 525], [2021], "vab")
data = {}
for c in codes:
    p, area, density = [pop[c, v, 2022] for v in (93, 6318, 614)]
    p0 = change[c, 93, 2022] - change[c, 5936, 2022]
    va = [vab[c, v, 2021] for v in (498, 513, 517, 6575, 525)]
    z = [int(gdp[c, 37, y]) for y in years]
    check(
        min(p, p0, density, area, *z) > 0
        and p == change[c, 93, 2022]
        and abs(sum(va[1:]) - va[0]) <= 3
        and min(va) > 0,
        c,
    )
    data[c] = dict(
        regiao=reg[c]["regiao-imediata"]["id"],
        pop2010_comp=int(p0),
        pop2022=int(p),
        km2=area,
        densidade=density,
        vab2021=va,
        pib=z,
    )
payload = (
    json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"
)
(OUT / "ibge.json").write_text(payload)
save(
    OUT / "02-fontes.json",
    dict(
        data_coleta="2026-12-27",
        fonte="IBGE, SIDRA e API de Localidades",
        fontes=sources,
        nota="PIB de 2006 a 2023 e VAB de 2021 em mil reais correntes. VAB em ordem total, agropecuária, indústria, serviços exceto administração, administração pública. População compatibilizada de 2010 calculada por diferença da tabela 4709. Densidade em hab/km².",
        sha256=sha(payload.encode()),
    ),
)
