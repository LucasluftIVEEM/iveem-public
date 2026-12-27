"""Confere os cinco cenários documentados da R13 e exporta só as diferenças."""
import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
TOL = 1e-10
THRESHOLDS = [.01, .02, .03, .04, .05]


def num(r, key):
    return float(r[key]) if r[key] else None


def ratio(r, rc, rt):
    total, tax = num(r, rc), num(r, rt)
    return None if not total or tax is None else 1 - tax / total


def near(a, b):
    return a is b if a is None or b is None else math.isclose(a, b, rel_tol=0, abs_tol=TOL)


def validate(tables):
    public = {(r[0], r[1]): r[3] for r in json.loads((ROOT / "data/iveem.json").read_bytes()) if r[1] >= 2015}
    data, totals = {}, []
    for tau, path in zip(THRESHOLDS, tables):
        with path.open(encoding="utf-8-sig", newline="") as source:
            rows = list(csv.DictReader(source, delimiter=";"))
        by_key = {(r["codigo_ibge_7d"], int(r["ano"])): r for r in rows}
        if len(rows) != 3591 or by_key.keys() != public.keys():
            raise ValueError("Cobertura incompleta")
        gaps = {}
        for key, r in by_key.items():
            dca = ratio(r, "rc_dca_bruta", "rt_dca_bruta")
            rreo = ratio(r, "rc_rreo", "rt_rreo")
            if not near(dca, num(r, "ff_dca_original")) or not near(rreo, num(r, "ff_rreo")):
                raise ValueError(f"Contas em desacordo em {key}")
            if None not in [dca, rreo]:
                gaps[key] = dca - rreo
        count = Counter()
        for (c, y), r in by_key.items():
            key = c, y
            if float(r["tau"]) != tau or r["versao_regra"] != "R13-v2":
                raise ValueError("Versão ou limiar inesperado")
            other = [gaps[c, t] for t in range(2015, 2024) if t != y and (c, t) in gaps]
            h = median(other) if len(other) >= 3 else None
            if not near(h, num(r, "dif_habitual")) or len(other) != int(r["n_anos_habitual"]):
                raise ValueError(f"Mediana divergente em {key}")
            initial, dca, rreo = (num(r, k) for k in ("ff_painel", "ff_dca_original", "ff_rreo"))
            final = initial
            action = "manter"
            if r["tratamento_anterior"] != "recuperado TCE-PR":
                if None in (rreo, h):
                    action = "sem comparacao"
                else:
                    estimate = rreo + h
                    trajectory = num(r, "ff_ref_trajetoria")
                    a, b = (num(r, k) for k in ("razao_rc_rreo_vizinhos", "razao_rt_rreo_vizinhos"))
                    plausible = a is not None and b is not None and .5 <= a <= 2 and 1/3 <= b <= 3
                    if dca is None:
                        if plausible and trajectory is not None and 0 <= estimate <= 1:
                            action, final = "preencher", estimate
                    elif abs(dca - estimate) <= tau:
                        if initial is None:
                            action, final = "preencher", dca
                    elif plausible and trajectory is not None and abs(estimate - trajectory) < abs(dca - trajectory):
                        action, final = "substituir", estimate
            if not r["decisao"].startswith(action) or not near(final, num(r, "ff_final")):
                raise ValueError(f"Decisão divergente em {key} com limiar {tau}")
            if not (0 <= final <= 1) or (tau == .02 and not near(final, public[key])):
                raise ValueError(f"Referência divergente em {key}")
            count[action] += 1
            series = data.setdefault(f"{c}/{y}", [])
            series.append(None if near(final, public[key]) else final)
        totals.append([count["substituir"], count["preencher"], count["sem comparacao"]])
    return {"limiares": THRESHOLDS, "decisoes": totals, "n": len(public),
            "alteracoes": {k: v for k, v in sorted(data.items()) if any(x is not None for x in v)}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("arquivos", nargs=5, type=Path, help="Cinco CSV da A24 03B na ordem de 0,01 a 0,05")
    result = validate(cli.parse_args().arquivos)
    print("window.IVEEM_LIMIARES=" + json.dumps(result, separators=(",", ":")) + ";")
