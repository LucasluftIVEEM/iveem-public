"""Implementação alternativa. Lê insumos autorizados, sem importar os scripts da pesquisa."""

import sys, csv, json, io, hashlib, re, unicodedata, statistics, math, zipfile
from collections import Counter
from pathlib import Path
from lxml import html

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ciencia"
years = range(2006, 2024)
SOF = {
    20,
    21,
    26,
    27,
    28,
    29,
    30,
    58,
    59,
    60,
    61,
    62,
    63,
    64,
    65,
    66,
    69,
    70,
    71,
    72,
    73,
    74,
}
EXP = {1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 16, 17, 19, 20, 24, 29, 30, 52}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(p):
    return json.loads(p.read_bytes())


def save(p, x):
    p.write_text(json.dumps(x, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def standard(s):
    return re.sub("[^A-Z]", "", unicodedata.normalize("NFD", s.upper()))


def cities():
    data = (ROOT / "assets/portal-catalogo.js").read_text()
    catalog = json.loads(re.search(r"^window\.IVEEM_CITIES=(.*);$", data, re.M)[1])
    codes = {standard(n): c for c, n in catalog}
    check(len(codes) == len(set(codes.values())) == 399, "IBGE")
    return codes


def fiscal(codes, tau):
    with tau.open(encoding="utf-8-sig") as f:
        r13 = list(csv.DictReader(f, delimiter=";"))
    gaps = {}
    for r in r13:
        vals = [r[k] for k in ["rc_dca_bruta", "rt_dca_bruta", "rc_rreo", "rt_rreo"]]
        if all(vals):
            a, b, x, y = map(float, vals)
            if a and x:
                gaps[r["codigo_ibge_7d"], int(r["ano"])] = y / x - b / a
    ff, inter, kind = {}, {}, {}
    for y in years:
        s = read(ROOT / f"data/receitas/{y}.json")
        for c in codes:
            meta = s.get("meta", {}).get(c)
            t = kind[c, y] = meta[0] if meta else "direta"
            delta = 0
            if t == "interp":
                inter[c, y] = meta[1:]
                continue
            if meta:
                rc, rt = meta[1:3]
                if t == "rreo":
                    sample = [
                        gaps[c, j]
                        for j in range(2015, 2024)
                        if j != y and (c, j) in gaps
                    ]
                    delta = statistics.median(sample)
                    check(
                        len(sample) == meta[4] >= 3 and abs(delta - meta[3]) < 1e-10,
                        "Mediana R13",
                    )
            else:
                acc = s["accounts"][c]
                items = [(s["labels"][i][2], v) for i, v in zip(acc[::2], acc[1::2])]
                (rc,), (rt,) = (
                    [v for k, v in items if k == key] for key in ["rc", "rt"]
                )
            check(0 <= rt <= rc and rc > 0, (c, y, t))
            ff[c, y] = (rc - rt) / rc + delta
    for (c, y), (a, b, lo, hi) in inter.items():
        check(
            a < y < b and abs(ff[c, a] - lo) + abs(ff[c, b] - hi) < 1e-10,
            (c, y, lo, hi, ff[c, a], ff[c, b]),
        )
        ff[c, y] = ((b - y) * ff[c, a] + (y - a) * ff[c, b]) / (b - a)
    return ff, kind


def vaf(raw, names, year):
    tree = html.fromstring(raw, parser=html.HTMLParser(no_network=True))
    rows = [
        [c.text_content().strip() for c in tr.xpath("./td|./th")]
        for tr in tree.iter("tr")
    ]
    (i,) = [
        k
        for k, row in enumerate(rows)
        if len(row) > 3 and "VALORADICIONADOFISCAL" in standard(row[3])
    ]
    check(rows[i + 1][4] == str(year), "ano VAF")
    alias = dict(
        BELAVISTADOCAROBA="BELAVISTADACAROBA",
        SANTACRUZDOMONTECASTELO="SANTACRUZDEMONTECASTELO",
        SAOJORGEDOOESTE="SAOJORGEDOESTE",
    )
    result = {}
    for row in rows[i + 2 :]:
        if len(row) > 4 and row[0].isdigit():
            name = standard(row[1])
            code = names[alias.get(name, name)]
            check(code not in result, "VAF duplicado")
            result[code] = int(row[4].replace(".", ""))
    check(len(result) == 399 and min(result.values()) > 0, "VAF")
    return result


def rebuild(p, bcb, tau, local):
    names = cities()
    codes = sorted(names.values())
    ff, kind = fiscal(codes, tau)
    audit = {
        "serie": "2026.12.22-r13-recup.1",
        "origem_rais": "agregados por município e divisão",
        "tratamento_FF": Counter(kind.values()),
        "sha256_tau": sha(tau.read_bytes()),
        "anos": [],
    }
    a07 = read(p / "a07_brutos.json")
    a08 = {r["ano"]: r["vaf_relatorio_sha256"] for r in read(p / "a08.json")["anos"]}
    rais = {r["ano"]: r["sha256"] for r in read(p / "fontes_rais.json")["arquivos"]}
    z = zipfile.ZipFile(p / "base.zip")
    missing = set(read(p / "metadados_rais.json")["regra_cnae_2008"]["municipios"])
    check(missing == {"4107553", "4117255", "4118501"}, "CNAE")
    refs = {r["ano"]: r for r in read(ROOT / "analises/01-comex.json")["anos"]}
    db = {}
    for y in years:
        raw = (
            (p / "rais_2011.csv").read_bytes()
            if y == 2011
            else z.read(
                next(
                    n
                    for n in z.namelist()
                    if n.endswith(f"rais_pr_municipio_divisao_{y}.csv")
                )
            )
        )
        check(sha(raw) == rais[y], ("RAIS", y))
        jobs = {c: {} for c in codes}
        for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";"):
            d, n, city = (
                int(r["divisao_cnae"]),
                int(r["vinculos_ativos"]),
                r["codigo_ibge_7d"],
            )
            check(int(r["ano"]) == y and n >= 0 and d not in jobs[city], "RAIS")
            if d != 84:
                jobs[city][d] = n
        vr = (p / f"vaf_{y}.html").read_bytes()
        check(sha(vr) == a08[y], "VAF íntegro")
        values = vaf(vr, names, y)
        rates = read(bcb / f"{y}.json")
        rate = statistics.mean(float(q["valor"]) for q in rates)
        fob, kg = Counter(), Counter()
        h = hashlib.sha256()
        count = 0
        with (p / f"comex_{y}.csv").open("rb") as f:
            header = f.readline()
            h.update(header)
            check(
                header.replace(b'"', b"").strip()
                == b"CO_ANO;CO_MES;SH4;CO_PAIS;SG_UF_MUN;CO_MUN;KG_LIQUIDO;VL_FOB",
                "Comex",
            )
            for line in f:
                h.update(line)
                if b';"PR";' not in line and b";PR;" not in line:
                    continue
                year, _, _, _, state, code, mass, val = (
                    line.replace(b'"', b"").decode("latin1").split(";")
                )
                check(int(year) == y and state == "PR" and code in jobs, "código Comex")
                count += 1
                fob[code] += int(val)
                kg[code] += int(mass)
        check(
            h.hexdigest() == a07[str(y)]["sha256_origem"]
            and count == a07[str(y)]["linhas_parana"],
            "Comex íntegro",
        )
        canonical = "".join(f"{c};{fob[c]};{kg[c]}\n" for c in codes)
        check(sha(canonical.encode()) == refs[y]["sha256"], "API Comex")
        for c in codes:
            j = jobs[c]
            n = sum(j.values())
            cp = (86 * sum(v * v for v in j.values()) - n * n) / (85 * n * n)
            bs = sum(v for k, v in j.items() if k not in SOF) / n
            ese = sum(v for k, v in j.items() if k in EXP) / n
            shannon = 1 + sum(
                (v / n) * math.log(v / n) for v in j.values() if v
            ) / math.log(86)
            if y == 2008 and c in missing:
                cp = bs = ese = shannon = None
            db[c, y] = [
                n,
                cp,
                ff[c, y],
                bs,
                ese,
                fob[c] * rate / values[c],
                shannon,
                kind[c, y],
            ]
        audit["anos"].append(
            dict(
                ano=y,
                sha256_rais=rais[y],
                sha256_vaf=a08[y],
                sha256_comex=h.hexdigest(),
                linhas_PR=count,
                cotacoes=len(rates),
                cambio=rate,
                sha256_bcb=sha((bcb / f"{y}.json").read_bytes()),
            )
        )
        print(y, count, flush=True)

    def bounds(y):
        values = [
            [row[k] for (c, t), row in db.items() if t <= y and row[k] != None]
            for k in (4, 5)
        ]
        return [(min(seq), max(seq)) for seq in values]

    ext = {y: bounds(y) for y in years}
    audit["extremos_ESE_IEXP"] = ext[2023]
    for (c, y), r in db.items():
        for end in (2023, y):
            de = (
                sum((v - a) / (b - a) for v, (a, b) in zip(r[4:6], ext[end])) / 2
                if r[4] != None
                else None
            )
            r.extend([de, (sum(r[1:4]) + de) / 4 if de != None else None])
    # Só depois do cálculo a matriz publicada entra no processo.
    public = read(ROOT / "data/iveem.json")
    check(
        len(public) == len(db) == 7182 and {(r[0], r[1]) for r in public} == db.keys(),
        "painel",
    )
    checks = {}
    for i, (key, col) in enumerate(
        zip(["CP", "FF", "BSOF", "DEXT", "IVEEM"], [1, 2, 3, 8, 9]), 2
    ):
        dif = []
        for row in public:
            a, b = row[i], db[row[0], row[1]][col]
            check((a is None) == (b is None), ("ausência", row[:2], key))
            if a != None:
                dif.append(abs(a - b))
        checks[key] = dict(
            n=len(dif),
            ausentes=len(db) - len(dif),
            maximo=max(dif),
            fora=sum(x > 1e-10 for x in dif),
        )
    print(checks)
    check(not any(r["fora"] for r in checks.values()), "diferenças no painel")
    audit.update(comparacoes=checks, tolerancia=1e-10)
    save(OUT / "01-reconstrucao.json", audit)
    save(local, [[*k, *v] for k, v in sorted(db.items())])


if __name__ == "__main__":
    rebuild(*map(Path, sys.argv[1:]))
