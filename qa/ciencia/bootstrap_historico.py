"""Reprodução da Tabela 11 com insumos autorizados, exclusivamente locais.

Não transfere dados, não escreve na série publicada e não executa notebooks.
A ordem dos grupos históricos faz parte da realização Monte Carlo.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

SEED = 20260813
REF = [0.112, 0.005, 0.0002, 0.0926, 0.0012, 0.0002]
HASH_EVENTOS = {
    "bf38d6733885cecb0c37a2a249fea73fe7cd535b61d32e99185fd58582bfcadc",
    "206ca688a68d27416f2f1cf94d841b8ca54aa91df3b3ea1c81b5ec92dfc9c363",
}
HASH_MAPA = "095f7ea07176c5156f62c2608558f7c4de29faf22d0e2eeb800830c746094b7e"
# Ordem dos códigos oficiais correspondente aos identificadores históricos 413–451.
MICRO_HISTORICA = (
    41015, 41035, 41039, 41037, 41004, 41002, 41001, 41007, 41025, 41023,
    41006, 41038, 41034, 41010, 41020, 41013, 41005, 41014, 41022, 41016,
    41026, 41033, 41028, 41012, 41027, 41011, 41029, 41021, 41018, 41024,
    41003, 41030, 41017, 41008, 41031, 41019, 41032, 41036, 41009,
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(X, y, labels, B, seed=SEED):
    require(B > 0, "B deve ser positivo")
    _, g = np.unique(labels, return_inverse=True)
    G = int(g.max()) + 1
    N, k = X.shape
    require(G > 1 and N > k and np.linalg.matrix_rank(X) == k, "Modelo singular")
    L = np.eye(G)[g]
    V = np.linalg.inv(X.T @ X)
    Q = V @ X.T
    X0 = np.delete(X, 1, axis=1)
    fit = X0 @ np.linalg.lstsq(X0, y, rcond=None)[0]
    S = L.T * Q[1]
    adj = G / (G - 1) * (N - 1) / (N - k)
    b = Q @ y
    t = b[1] / np.sqrt(adj * np.sum((S @ (y - X @ b)) ** 2))
    require(np.isfinite(t), "Estatística observada indefinida")
    Y = (y - fit)[:, None] * L
    b0 = Q @ fit
    M = Q @ Y
    c = S @ (fit - X @ b0)
    C = S @ (Y - X @ M)
    rng = np.random.default_rng(seed)
    K = 0
    for start in range(0, B, 10000):
        w = rng.choice([-1., 1.], (min(10000, B - start), G))
        ts = (b0[1] + w @ M[1]) / np.sqrt(adj * np.sum((c[None, :] + w @ C.T) ** 2, axis=1))
        require(np.isfinite(ts).all(), "Estatística bootstrap indefinida")
        K += int(np.sum(np.abs(ts) >= abs(t)))
    return {"t": float(t), "B": B, "K": K, "p": (K + 1) / (B + 1)}


def reproduce(events, mapping, B):
    require(sha(events) in HASH_EVENTOS, "Edição de eventos desconhecida")
    require(sha(mapping) == HASH_MAPA, "Mapeamento histórico diferente")
    with events.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    with mapping.open(encoding="utf-8-sig", newline="") as f:
        m = {r["cod_mun"]: r for r in csv.DictReader(f)}
    require(len(m) == 399 and len(rows) == 1197, "Cobertura")
    rows.sort(key=lambda r: (int(r["ano_inicial"]), r["codigo_ibge_7d"]))
    require({(r["codigo_ibge_7d"], int(r["ano_inicial"])) for r in rows}
            == {(c, t) for c in m for t in (2007, 2013, 2019)}, "Grade de episódios")
    require({int(r["micro_id"]) for r in m.values()} == set(range(413, 452)), "IDs históricos")
    X = np.array([[1, float(r["ieem"]), int(r["ano_inicial"] == "2013"),
                   int(r["ano_inicial"] == "2019")] for r in rows])
    result = []
    for group, num in [("micro_id", 39), ("regiao_imediata_id", 29)]:
        labels = [int(m[r["codigo_ibge_7d"]][group]) for r in rows]
        require(len(set(labels)) == num, "Quantidade de grupos")
        for lim, expected in [(0, 431), (5, 244), (10, 140)]:
            y = np.array([float(r[f"crise_{lim}pct"]) for r in rows])
            require(np.isin(y, [0, 1]).all() and y.sum() == expected, "Desfechos")
            result.append({"grupo": group, "limiar": lim, "eventos": expected,
                           **run(X, y, labels, B)})
    if B == 4999:
        require([r["p"] for r in result] == REF, "Divergência com a Tabela 11")
    return {"n": len(rows), "eventos_sha256": sha(events), "mapa_sha256": sha(mapping),
            "semente": SEED, "resultados": result}


def self_test():
    # Dados exclusivamente artificiais. Confronto com regressão OLS repetida,
    # não com as mesmas fórmulas vetorizadas do algoritmo principal.
    rng = np.random.default_rng(731)
    g = np.repeat(np.arange(8), 9)
    x = rng.normal(size=len(g))
    X = np.column_stack([np.ones(len(g)), x, np.tile(np.arange(3) == 1, 24),
                         np.tile(np.arange(3) == 2, 24)])
    y = (rng.normal(size=len(g)) + 0.4 * x > 0).astype(float)
    N, k = X.shape
    G = len(np.unique(g))
    V = np.linalg.inv(X.T @ X)
    adj = G / (G - 1) * (N - 1) / (N - k)

    def t_stat(outcome):
        b = np.linalg.lstsq(X, outcome, rcond=None)[0]
        u = outcome - X @ b
        scores = np.array([X[g == j].T @ u[g == j] for j in range(G)])
        cov = adj * V @ scores.T @ scores @ V
        return b[1] / np.sqrt(cov[1, 1])

    B = 127
    X0 = np.delete(X, 1, axis=1)
    fit = X0 @ np.linalg.lstsq(X0, y, rcond=None)[0]
    w = np.random.default_rng(SEED).choice([-1., 1.], (B, G))
    t = t_stat(y)
    K = sum(abs(t_stat(fit + (y - fit) * row[g])) >= abs(t) for row in w)
    fast = run(X, y, g, B)
    require(np.isclose(t, fast["t"], rtol=1e-10, atol=1e-10), "t divergente")
    require(K == fast["K"], "Contagem Monte Carlo divergente")
    require(fast["p"] == (K + 1) / (B + 1), "Correção Monte Carlo")
    require(len(MICRO_HISTORICA) == len(set(MICRO_HISTORICA)) == 39, "Permutação")
    require(set(MICRO_HISTORICA) == set(range(41001, 41040)), "Códigos IBGE")
    require([round((k + 1) / 5000, 4) for k in (559, 24, 0, 462, 5, 0)] == REF,
            "Referências históricas")
    return {"status": "aprovado", "amostra": "artificial", "B": B, "K": int(K),
            "p": fast["p"], "nota": "O CI não lê os dados restritos da monografia."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("eventos", type=Path, nargs="?")
    p.add_argument("mapa", type=Path, nargs="?")
    p.add_argument("--B", type=int, default=4999)
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        result = self_test()
    else:
        require(a.eventos is not None and a.mapa is not None, "Informe eventos e mapa")
        result = reproduce(a.eventos, a.mapa, a.B)
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
