"""Confere a Tabela 10. Requer a base mestra autorizada, numpy e scipy."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import rankdata, spearmanr

PUBLISHED = [
    (6608, 5964, 7226), (6713, 5919, 7552), (6880, 5780, 7925),
    (4975, 4388, 5586), (5550, 4861, 6146), (6126, 5412, 6853),
    (5332, 4770, 5898), (6111, 5472, 6790), (5950, 5149, 6791),
]


def auc(scores, events):
    n = events.sum(axis=-1)
    denom = n * (events.shape[-1] - n)
    if np.any(denom == 0):
        raise ValueError("Amostra com uma única classe")
    ranks = rankdata(scores, axis=-1, method="average")
    return ((ranks * events).sum(axis=-1) - n * (n + 1) / 2) / denom


def verify(file):
    root = Path(__file__).resolve().parents[1]
    public = {(r[0], r[1]): r for r in json.loads((root / "data/iveem.json").read_bytes())}
    with file.open(encoding="utf-8-sig", newline="") as source:
        base = list(csv.DictReader(source, delimiter=";"))
    results, sensitivity = [], []
    for year in (2007, 2013, 2019):
        rows = sorted((r for r in base if int(r["ano"]) == year), key=lambda r: r["codigo_ibge_7d"])
        if len(rows) != 399 or len({r["codigo_ibge_7d"] for r in rows}) != 399:
            raise ValueError("Cobertura municipal inválida")
        series = [public[(r["codigo_ibge_7d"], year)] for r in rows]
        scores = np.array([r[6] for r in series])
        if any(abs(float(r["ieem"]) - s) > 1e-10 for r, s in zip(rows, scores)):
            raise ValueError("Escore diferente da série publicada")
        keep = np.array(["FF_INTERPOLADA" not in r[7] for r in series])
        loss = np.array([float(r["perda_emprego"]) for r in rows])
        corr = spearmanr(scores[keep], loss[keep])
        sensitivity.append(dict(ano=year, n=int(keep.sum()), rho=float(corr.statistic),
                                p_bilateral_assintotico=float(corr.pvalue)))
        for threshold in (0, 5, 10):
            events = np.array([int(r[f"crise_{threshold}pct"]) for r in rows])
            if not np.isin(events, [0, 1]).all():
                raise ValueError("Indicador inválido")
            seed = 20260813 + year + threshold
            index = np.random.default_rng(seed).choice(399, (1000, 399), replace=True)
            draws = auc(scores[index], events[index])
            bounds = np.quantile(draws, [.025, .975], method="linear")
            values = [float(auc(scores, events)), *map(float, bounds)]
            if tuple(math.trunc(v * 10000) for v in values) != PUBLISHED[len(results)]:
                raise ValueError(f"Rever {year}, limiar {threshold}")
            results.append(dict(ano=year, limiar=threshold, semente=seed, auc=values[0],
                                inferior=values[1], superior=values[2]))
    return {"tabela": 10, "reamostragens_por_caso": 1000, "municipios": 399,
            "valores_conferidos_em_quatro_casas": 27, "resultados": results,
            "spearman_sem_ff_interpolada": sensitivity}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mestra", type=Path)
    print(json.dumps(verify(parser.parse_args().mestra), indent=2, allow_nan=False))
