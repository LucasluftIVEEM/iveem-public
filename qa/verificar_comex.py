"""Confronta os totais do Comex Stat com o resumo do arquivo histórico do IVEEM."""
import argparse
import csv
import hashlib
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "https://api-comexstat.mdic.gov.br/cities"
REFERENCE = ROOT / "analises/01-comex.json"
YEARS = list(range(2006, 2024))
CODES = sorted({r[0] for r in json.loads((ROOT / "data/iveem.json").read_bytes())})


def check(condition, message):
    if not condition:
        raise ValueError(message)


def fetch(cache, key, params=None):
    file = cache / (key + ".json") if cache else None
    if file and file.exists():
        raw = file.read_bytes()
    else:
        endpoint = URL + ("?language=pt" if params else "/filters/" + key)
        data = json.dumps(params).encode() if params else None
        req = urllib.request.Request(endpoint, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=65) as response:
            raw = response.read()
        time.sleep(.6)
    result = json.loads(raw)
    check(result.get("success") and result.get("data"), "Falha de consulta em " + key)
    if file and not file.exists():
        file.write_bytes(raw)
    return result["data"]


def summarize(year, values):
    lines = [f"{code};{values[code][0]};{values[code][1]}\n" for code in CODES]
    return {"ano": year, "municipios": len(values),
            "fob_usd": sum(x[0] for x in values.values()),
            "kg_liquido": sum(x[1] for x in values.values()),
            "sha256": hashlib.sha256("".join(lines).encode()).hexdigest()}


def reference(file):
    from decimal import Decimal
    data = {y: {} for y in YEARS}
    with file.open(encoding="utf-8-sig", newline="") as source:
        for r in csv.DictReader(source, delimiter=";"):
            y, code = int(r["ano"]), r["codigo_ibge_7d"]
            check(code not in data[y], "Chave repetida")
            vals = [Decimal(r[k]) for k in ("vl_fob_usd", "kg_liquido")]
            check(all(x == int(x) and x >= 0 for x in vals), "Valor histórico inválido")
            data[y][code] = list(map(int, vals))
    check(all(sorted(v) == CODES for v in data.values()), "Referência incompleta")
    return data


def verify(cache, historical=None):
    check(len(CODES) == 399, "Catálogo inválido")
    if cache:
        cache.mkdir(exist_ok=True, parents=True)
    expected = {r["ano"]: r for r in json.loads(REFERENCE.read_bytes())["anos"]} if not historical else {}
    state, = [int(r["id"]) for r in fetch(cache, "state")[0] if r["text"] == "Paraná"]
    cities = {r["text"]: str(r["id"]) for r in fetch(cache, "city")[0] if r["text"].endswith(" - PR")}
    check(sorted(cities.values()) == CODES, "Os códigos da API diferem da base")
    output = []
    for y in YEARS:
        query = {"flow": "export", "monthDetail": False,
                 "period": {"from": f"{y}-01", "to": f"{y}-12"},
                 "filters": [{"filter": "state", "values": [state]}],
                 "details": ["city"], "metrics": ["metricFOB", "metricKG"]}
        rows = fetch(cache, str(y), query)["list"]
        check(0 < len(rows) <= 399, f"Resposta inválida em {y}")
        actual = {}
        for row in rows:
            c = cities[row["noMunMinsgUf"]]
            check(c not in actual and int(row["year"]) == y, f"Chave inválida em {y}")
            pair = [str(row[k]) for k in ("metricFOB", "metricKG")]
            check(all(v.isdecimal() for v in pair), f"Métrica inválida em {y}")
            actual[c] = list(map(int, pair))
        count = len(actual)
        for c in CODES:
            actual.setdefault(c, [0, 0])
        summary = summarize(y, actual)
        if historical:
            diff = [c for c in CODES if historical[y][c] != actual[c]]
            check(not diff, f"{y} municípios divergentes {diff}")
        else:
            check(all(expected[y][k] == v for k, v in summary.items()), f"Totais ou valores municipais divergentes em {y}")
        output.append(dict(summary, linhas_api=count, sem_linha_api=399-count))
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cache", type=Path, help="Diretório externo opcional de respostas da API")
    cli.add_argument("--historico", type=Path, help="CSV histórico com os totais por município e ano")
    args = cli.parse_args()
    records = verify(args.cache, reference(args.historico) if args.historico else None)
    print(json.dumps({"fonte": URL, "fluxo": "export", "uf": "Paraná",
                      "pares": sum(x["municipios"] for x in records),
                      "campos": ["vl_fob_usd", "kg_liquido"], "divergencias": 0,
                      "anos": records}, indent=2, ensure_ascii=False))
