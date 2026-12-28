"""Validação suplementar da Tabela 11 com pesos por grupo e dados restritos fora da raiz pública."""

import sys
import numpy as np
from reconstruir import OUT, Path, read, check, sha, save


def counts(X, y, labels, seed, reps):
    # No modelo nulo há apenas efeitos de episódio. Para cada bloco de sorteios,
    # pré-agrupar X' e0 e os termos do sanduíche dá a mesma estatística que
    # ajustar uma regressão a cada amostra. O fator CR1 comum cancela em |t*| >= |t|.
    groups = np.unique(labels, return_inverse=True)[1]
    size = groups.max() + 1
    restricted = X[:, [0, 2, 3]]
    residual = y - restricted @ np.linalg.lstsq(restricted, y, rcond=None)[0]
    inv = np.linalg.inv(X.T @ X)
    influence = X @ inv[:, 1]
    indicators = np.eye(size)[groups]
    # Cada linha resume a contribuição do grupo, sem gravar esses agregados.
    by_group = indicators.T @ (X * residual[:, None])
    delta = by_group @ inv
    leverage = indicators.T @ (X * influence[:, None])
    a = by_group @ inv[:, 1]

    def statistic(W):
        b = W @ delta
        score = W * a - b @ leverage.T
        return abs(b[:, 1]) / np.sqrt(np.sum(score**2, axis=1))

    observed = statistic(np.ones((1, size)))[0]
    rng = np.random.default_rng(seed)
    limits = sorted(reps)
    hits = drawn = 0
    result = {}
    for limit in limits:
        while drawn < limit:
            steps = min(4096, limit - drawn)
            w = rng.choice([-1.0, 1.0], size=(steps, size))
            values = statistic(w)
            check(np.isfinite(values).all(), "estatísticas")
            if drawn == 0:
                for weights, v in zip(w[:5], values[:5]):
                    z = y - residual + residual * weights[groups]
                    b = np.linalg.lstsq(X, z, rcond=None)[0]
                    u = z - X @ b
                    direct = abs(b[1]) / np.linalg.norm(indicators.T @ (u * influence))
                    check(abs(v - direct) < 1e-9, "verificação por ajuste direto")
            hits += int((values >= observed).sum())
            drawn += steps
        result[limit] = {"K": hits, "p": (hits + 1) / (limit + 1)}
    return result


def analyze(matrix, regions, workbook=None):

    baseline = read(OUT / "09-bootstrap.json")
    check(
        sha(regions.read_bytes()) == baseline["insumos"]["ibge_resposta"],
        "versão das regiões",
    )
    labels = {
        str(r["id"]): (r["microrregiao"]["id"], r["regiao-imediata"]["id"])
        for r in read(regions)
    }
    if workbook is not None:
        import openpyxl

        digest = sha(workbook.read_bytes())
        wb = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
        rows = list(wb["Mapeamento PR"].values)
        wb.close()
        check(
            rows[0] == ("cod_mun", "municipio", "micro_id", "regiao_imediata_id"),
            "cabeçalho",
        )
        geo = {str(c): (int(m), int(g)) for c, _, m, g in rows[1:]}
        check(
            len(rows) == 400 and len(geo) == 399 and geo.keys() == labels.keys(),
            "municípios",
        )
    else:
        ref = read(OUT / "09-rechecagem.json")
        digest = ref["sha256_planilha"]
        order = {
            m: i
            for i, m in enumerate(ref["ordem_ibge_por_id_historico_413_a_451"], 413)
        }
        geo = {c: (order[m], g) for c, (m, g) in labels.items()}
        check(len(geo) == 399, "cobertura do IBGE")
    key = sorted(geo)
    link = sorted({(geo[c][0], labels[c][0]) for c in key})
    check(
        len(link) == 39
        and [l for l, r in link] == list(range(413, 452))
        and len({r for l, r in link}) == 39,
        "biunivocidade",
    )
    check(
        all(geo[c][1] == labels[c][1] for c in key)
        and len({r[1] for r in labels.values()}) == 29,
        "imediatas",
    )
    db = {(c, y): r for c, y, *r in read(matrix)}
    sample = [
        (c, t, u) for t, u in [(2007, 2009), (2013, 2016), (2019, 2020)] for c in key
    ]
    X = np.array(
        [[1, 10 * db[c, t][9], int(t == 2013), int(t == 2019)] for c, t, u in sample]
    )
    n = np.array([db[c, t][0] for c, t, u in sample])
    change = n - np.array([db[c, u][0] for c, t, u in sample])
    report = []
    for r in baseline["resultado"]:
        micro = r["grupo"] == "microrregiao"
        k = r["limiar"]
        y = (100 * change >= k * n if k else change > 0).astype(float)
        official = np.tile([labels[c][0 if micro else 1] for c in key], 3)
        hist = np.tile([geo[c][0 if micro else 1] for c in key], 3)
        historical = counts(X, y, hist, 20260813, [4999])[4999]
        current = counts(X, y, official, 20260813, [4999, 499999])
        check(
            historical["K"] == r["K"]
            and historical["p"] == r["p_monografia"] == r["p_reproduzido"],
            ("histórico", r["grupo"], k, historical),
        )
        check(
            current[4999]["p"] == r["p_codigos_IBGE"]
            and current[499999]["p"] == r["p_IBGE_B499999"],
            ("IBGE", r["grupo"], k, current),
        )
        report.append(
            dict(
                grupo=r["grupo"],
                limiar=k,
                historico_4999=historical,
                ibge_4999=current[4999],
                ibge_499999=current[499999],
            )
        )
    return dict(
        data="2026-12-28",
        semente=20260813,
        n=len(sample),
        sha256_planilha=digest,
        sha256_api=sha(regions.read_bytes()),
        municipios=len(key),
        microrregioes=len(link),
        imediatas=29,
        particoes_identicas=True,
        ordem_ibge_por_id_historico_413_a_451=[r for l, r in link],
        resultados=report,
    )


if __name__ == "__main__":
    result = analyze(*map(Path, sys.argv[1:]))
    if len(sys.argv) == 4:
        save(OUT / "09-rechecagem.json", result)
    else:
        check(result == read(OUT / "09-rechecagem.json"), "ordem histórica publicada")
    print(
        "Seis resultados históricos, seis por código IBGE e seis sensibilidades conferidos."
    )
