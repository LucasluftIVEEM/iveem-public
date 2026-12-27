"""Testes de identificação e previsão temporal. Todos os insumos desta etapa são públicos."""

from validacao import inputs
from reconstruir import read, save, check, OUT
import numpy as np
from scipy.stats import t

d, ids, g, z, scores = inputs()
ex = read(OUT / "04-expansivo.json")


def ic(x, y, groups):
    X = np.column_stack((np.ones(len(x)), x))
    inv = np.linalg.inv(X.T @ X)
    b = inv @ X.T @ y
    u = y - X @ b
    G = np.unique(groups)
    n, J = len(y), len(G)
    influences = np.array([X[groups == j].T @ u[groups == j] for j in G]) @ inv
    se = np.sqrt((influences[:, 1] ** 2).sum() * J / (J - 1) * (n - 1) / (n - 2))
    return dict(
        diferenca=b[1],
        ic95=(b[1] + se * t.ppf([0.025, 0.975], J - 1)).tolist(),
        p=2 * t.sf(abs(b[1] / se), J - 1),
        n=n,
        regioes=J,
    )


a = np.array([scores[c, 2019] for c in ids])
ix = a.argsort()
ix = np.r_[ix[:80], ix[-80:]]
high = np.arange(160) >= 80


def growth(year):
    return 100 * (z[:, year - 2006] - z[:, year - 2007])


def compare(values):
    return ic(high, values[ix], g[ix])


contrasts = {str(y): compare(growth(y)) for y in [2018, 2019, 2020]}
contrasts["placebo"] = compare(growth(2019) - growth(2018))
contrasts["dupla_diferenca"] = compare(growth(2020) - growth(2019))
contrasts["com_media_previa"] = compare(
    growth(2020) - (growth(2019) + growth(2018)) / 2
)
# Cada linha é um município no ano de destino, com regressores até o ano anterior.
samples = []
for y in range(2008, 2024):
    for i, c in enumerate(ids):
        v = ex[c][y - 2007]
        if v is None:
            continue
        check(0 <= v <= 1, "intervalo")
        samples.append([y, g[i], growth(y)[i], 1, z[i, y - 2007], growth(y - 1)[i], v])
rows = np.array(samples)


def metrics(e):
    return dict(
        n=len(e), MAE=np.abs(e).mean(), RMSE=np.sqrt((e**2).mean()), erro_medio=e.mean()
    )


pred = []
errors = {k: [] for k in ("media", "referencia", "referencia_com_indice")}
regions = []
for y in range(2016, 2024):
    train = rows[rows[:, 0] < y]
    test = rows[rows[:, 0] == y]
    check(train[:, 0].max() == y - 1 and len(test) > 0, "ordem temporal")
    report = dict(ano=y, treino=len(train), teste=len(test), excluidos=399 - len(test))
    regions.extend(test[:, 1])
    for k, ncols in zip(errors, [1, 3, 4]):
        X = train[:, 3 : 3 + ncols]
        beta = np.linalg.lstsq(X, train[:, 2], rcond=None)[0]
        check(np.linalg.matrix_rank(X) == ncols, "posto")
        err = test[:, 3 : 3 + ncols] @ beta - test[:, 2]
        errors[k].extend(err)
        report[k] = metrics(err)
    pred.append(report)
overall = {k: metrics(np.array(e)) for k, e in errors.items()}
delta = abs(np.array(errors["referencia_com_indice"])) - abs(
    np.array(errors["referencia"])
)
L = np.unique(regions)
weights = np.random.default_rng(20261227).multinomial(
    len(L), [1 / len(L)] * len(L), size=4999
)
totals = np.array([[delta[regions == j].sum(), np.sum(regions == j)] for j in L])
boot = weights @ totals
effect = {
    "delta_MAE": delta.mean(),
    "IC95_regional": np.quantile(boot[:, 0] / boot[:, 1], [0.025, 0.975]).tolist(),
    "anos_com_menor_MAE": sum(
        int(r["referencia_com_indice"]["MAE"] < r["referencia"]["MAE"]) for r in pred
    ),
}
results = dict(
    contrastes=contrasts,
    previsao=pred,
    global_por_observacao=overall,
    incremento=effect,
)
save(OUT / "04-tempo.json", results)
print(contrasts, overall, effect)
