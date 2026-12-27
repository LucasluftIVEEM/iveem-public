"""Estatísticas calculadas sobre a matriz reconstruída, sem importar a rotina original."""

import sys
import numpy as np
from scipy.stats import rankdata, spearmanr, norm
from scipy.special import expit, xlogy
from scipy.optimize import minimize
from reconstruir import read, save, Path, OUT, check

M = read(Path(sys.argv[1]))
codes = sorted({r[0] for r in M})
regs = {
    str(q["id"]): [q[k]["id"] for k in ("microrregiao", "regiao-imediata")]
    for q in read(Path(sys.argv[2]))
}
check(regs.keys() == set(codes), "Regiões")
db = {(c, t): r for c, t, *r in M}


def get(y, k):
    return np.array([db[c, y][k] for c in codes], float)


starts = [2007, 2013, 2019]


def stack(k, ys=starts):
    return np.concatenate([get(y, k) for y in ys])


def scale(x):
    return (x - x.min(0)) / np.ptp(x, axis=0)


def ranks(x):
    return rankdata(x, axis=0)


def quintile(x):
    return np.ceil(5 * (ranks(x) - 0.5) / len(x)).astype(int)


def stats(z):
    return dict(
        media=z.mean(), mediana=np.median(z), dp=z.std(ddof=1), min=z.min(), max=z.max()
    )


A = np.array([[r[j] for j in (1, 2, 3, 8)] for _, _, *r in M if r[9] != None])
s = A.mean(1)
P = A / A.sum(0)
w = 1 + xlogy(P, P).sum(0) / np.log(len(P))
w /= w.sum()
Z = (A - A.mean(0)) / A.std(0)
ev, U = np.linalg.eigh(Z.T @ Z / len(A))
pc = Z @ abs(U[:, -1])
alts = {
    "Shannon": A @ w,
    "postos": ranks(A).mean(1),
    "PCA": pc,
    "seletivo": (scale(A)[:, :3].sum(1) + A[:, 3]) / 4,
    "comum": scale(A).mean(1),
}
alts.update(
    {
        "sem " + k: np.delete(A, i, axis=1).mean(1)
        for i, k in enumerate(["CP", "FF", "BSOF", "DEXT"])
    }
)
res = {
    "T1_A1": {str(y): stats(get(y, 9)) for y in (2006, 2023)},
    "T2": {},
    "T4": spearmanr(A).statistic.tolist(),
    "T5": {},
    "T6": {},
    "pesos_Shannon": w.tolist(),
    "PCA_variancia": ev[-1] / 4,
    "sorteios": {},
    "T7": {},
    "T8": {},
    "T9_11_14_15_16": {},
    "T12_13": [],
}
for name, v in alts.items():
    diff = abs(quintile(s) - quintile(v))
    res["T6"][name] = [
        spearmanr(s, v).statistic,
        (diff == 0).mean(),
        (diff <= 1).mean(),
    ]
for y in starts:
    res["T5"][y] = [
        spearmanr(get(y, k), np.log(get(y, 0))).statistic for k in [9, 1, 2, 3, 8]
    ]
rng = np.random.default_rng(20260813)
W = rng.uniform(0.125, 0.375, (10000, 4))
for y in [2006, 2023]:
    a = get(y, 9)
    order = np.argsort(a)
    res["T2"][y] = [codes[i] for i in [*order[:5], *order[-5:][::-1]]]
    sims = (
        np.column_stack([get(y, k) for k in [1, 2, 3, 8]]) @ (W / W.sum(1)[:, None]).T
    )
    d = ranks(sims) - ranks(a)[:, None]
    res["sorteios"][y] = np.quantile(
        1 - 6 * (d * d).sum(0) / 399 / (399**2 - 1), [0.05, 0.5, 0.95]
    ).tolist()


def model(x, y):
    def loss(b):
        l = x @ b
        return np.logaddexp(0, (1 - 2 * y) * l).sum(), x.T @ (expit(l) - y)

    def hess(b):
        p = expit(x @ b)
        return (x.T * (p * (1 - p))) @ x

    opt = minimize(
        loss,
        np.zeros(x.shape[1]),
        jac=True,
        hess=hess,
        method="trust-exact",
        options={"gtol": 1e-10},
    )
    check(abs(opt.jac).max() < 1e-5, "convergência")
    return opt.x, np.linalg.inv(hess(opt.x))


def robust(x, u, V, g):
    J = np.unique(g)
    score = np.array([x[g == j].T @ u[g == j] for j in J]) @ V
    return np.sqrt(
        (score**2).sum(0) * len(J) / (len(J) - 1) * (len(u) - 1) / (len(u) - x.shape[1])
    )


def wild(x, y, g, seed=20260813, B=4999):
    # Modelo restrito a indicadores de episódio. Estatística t bilateral por conglomerado.
    d = np.delete(x, 1, axis=1)
    fitted = d @ np.linalg.lstsq(d, y, rcond=None)[0]
    V = np.linalg.inv(x.T @ x)
    G = np.unique(g, return_inverse=True)[1]
    L = np.eye(G.max() + 1)[G]
    score = L.T * (x @ V[:, 1])

    def t(outcomes):
        b = V @ x.T @ outcomes
        return abs(b[1]) / np.sqrt(((score @ (outcomes - x @ b)) ** 2).sum(0))

    base = t(y)
    weights = np.random.default_rng(seed).choice([-1.0, 1.0], (B, L.shape[1]))
    count = sum(
        int(np.sum(t(fitted[:, None] + (y - fitted)[:, None] * block[:, G].T) >= base))
        for block in np.array_split(weights, 1 + B // 200)
    )
    return (1 + count) / (B + 1)


def infer(label, ys, end, idx=9, control=False, positive=False):
    N = stack(0, ys)
    change = (N - stack(0, end)) / N
    comp = stack(idx, ys) * 10
    groups = np.tile(
        np.column_stack((np.arange(399), [regs[c] for c in codes])), (len(ys), 1)
    )
    x = np.column_stack(
        [np.ones(len(N)), comp, *np.repeat(np.eye(len(ys)), 399, 0).T[1:]]
    )
    if control:
        x = np.column_stack((x, np.log(N)))
    records = {}
    for k in (0, 5, 10):
        if positive and k == 0:
            continue
        loss = abs(change) if positive == "mod" else -change if positive else change
        y = (loss * 100 >= k if k else loss > 0).astype(float)
        beta, V = model(x, y)
        se = robust(x, y - expit(x @ beta), V, groups[:, 0])[1]
        b = beta[1]
        result = dict(
            n=len(y),
            eventos=int(y.sum()),
            OR=np.exp(b),
            OR_DP=np.exp(b * comp.std(ddof=1)),
            IC95=np.exp([b - 1.96 * se, b + 1.96 * se]).tolist(),
            p=2 * norm.sf(abs(b / se)),
        )
        if label == "principal":
            result["p_regional"] = [
                2 * norm.sf(abs(b / robust(x, y - expit(x @ beta), V, g)[1]))
                for g in groups.T[1:]
            ]
            result["p_wild"] = [wild(x, y, g) for g in groups.T[1:]]
            result["sensibilidade_micro_49999"] = wild(x, y, groups[:, 1], B=49999)
        records[k] = result
    res["T9_11_14_15_16"][label] = records


end = [2009, 2016, 2020]
infer("principal", starts, end)
infer("pseudo", starts, end, 11)
infer("antecipado", starts, [2008, 2015, 2020])
infer("posterior", starts, [2010, 2017, 2021])
infer("porte", starts, end, control=True)
for flag in (False, True):
    infer("2017-19_" + str(flag), [2017], [2019], control=flag)
    for test in ("mod", "ganho"):
        infer(test + "_" + str(flag), starts, end, control=flag, positive=test)
for i, year in enumerate(starts):
    loss = (stack(0) - stack(0, end)) / stack(0)
    test = np.repeat(np.arange(3) == i, 399)
    score = stack(9)[test]
    res["T7"][year] = [
        *spearmanr(score, loss[test]),
        loss[test].mean(),
        np.median(loss[test]),
    ]
    q = np.digitize(ranks(score), [80, 160, 239, 319], right=True)
    res["T8"][year] = [stats(loss[test][q == j]) for j in range(5)]
    for k in (0, 5, 10):
        y = (loss * 100 >= k if k else loss > 0).astype(float)
        for label, cols in [("IVEEM", [9]), ("4D", [1, 2, 3, 8]), ("CP", [1])]:
            X = np.column_stack([np.ones(len(y)), *[stack(j) for j in cols]])
            b, _ = model(X[~test], y[~test])
            p = expit(X[test] @ b)
            event = y[test] == 1
            auc = (p[event, None] > p[~event]).mean() + 0.5 * (
                p[event, None] == p[~event]
            ).mean()
            res["T12_13"].append(
                dict(
                    ano=year,
                    limiar=k,
                    modelo=label,
                    AUC=auc,
                    Brier=np.mean((p - event) ** 2),
                )
            )
            if label == "IVEEM":
                check(
                    abs(
                        auc
                        - read(OUT.parent / "analises/03-tabela10.json")["resultados"][
                            i * 3 + [0, 5, 10].index(k)
                        ]["auc"]
                    )
                    < 1e-10,
                    "AUC",
                )
res["D1"] = {str(k): int((get(2023, k) < get(2006, k)).sum()) for k in (9,)}
res["D1"]["sem_FF"] = int(
    (sum(get(2023, k) for k in (1, 3, 8)) < sum(get(2006, k) for k in (1, 3, 8))).sum()
)
res["T1"] = {}
for i in range(4):
    res["T4"][i][i] = 1.0  # definição da autocorrelação, evita truncar 1−ε
for yr in range(2006, 2024):
    a = get(yr, 9)
    a = a[np.isfinite(a)]
    res["T1"][yr] = [a.mean(), a.std(ddof=1), a.min(), a.max(), np.ptp(a)]
res["A1"] = [
    stats(col) | {"q1_q3": np.quantile(col, [0.25, 0.75]).tolist()}
    for col in np.column_stack((A, s)).T
]
res["E1_E2_E3"] = []
for yr in (2006, 2023):
    for group, ix in enumerate(np.array_split(get(2006, 0).argsort(kind="stable"), 4)):
        res["E1_E2_E3"].append(
            dict(
                ano=yr,
                quartil=group + 1,
                n=len(ix),
                iveem=stats(get(yr, 9)[ix]),
                rho=spearmanr(get(yr, 0)[ix], get(yr, 9)[ix]).statistic,
                dp=[get(yr, k)[ix].std(ddof=1) for k in [1, 2, 3, 8]],
            )
        )
x = np.column_stack([np.ones(399), np.log(get(2019, 0))])
y = get(2019, 9)
b = np.linalg.lstsq(x, y, rcond=None)[0]
u = y - x @ b
res["E4_E5"] = dict(
    beta=b.tolist(),
    se=np.sqrt(np.diag(np.linalg.inv(x.T @ x)) * (u @ u) / 397).tolist(),
    R2=1 - u.var() / y.var(),
    maiores_residuos=[codes[j] for j in u.argsort()[-5:][::-1]],
    maiores_indices=[codes[j] for j in y.argsort()[-5:][::-1]],
)
res["F1"] = []
N = stack(0)
loss = (N - stack(0, end)) / N
for k in (0, 5, 10):
    y = (loss >= k / 100 if k else loss > 0).astype(float)
    for ctrl in (False, True):
        x = np.column_stack(
            [
                np.ones(len(N)),
                *[10 * stack(j) for j in [1, 2, 3, 8]],
                *np.repeat(np.eye(3), 399, axis=0).T[1:],
            ]
        )
        if ctrl:
            x = np.column_stack([x, np.log(N)])
        b, V = model(x, y)
        se = robust(x, y - expit(x @ b), V, np.tile(np.arange(399), 3))
        for j in range(1, 5):
            res["F1"].append(
                dict(
                    limiar=k,
                    porte=ctrl,
                    dimensao=["CP", "FF", "BSOF", "DEXT"][j - 1],
                    OR=np.exp(b[j]),
                    IC95=np.exp([b[j] - 1.96 * se[j], b[j] + 1.96 * se[j]]).tolist(),
                    p=2 * norm.sf(abs(b[j] / se[j])),
                )
            )
m = res["T9_11_14_15_16"]


def odds(names):
    return [r["OR"] for n in names.split() for r in m[n].values()]


def metrics(k):
    v = np.array([r[k] for r in res["T12_13"]]).reshape(3, 9)
    return np.vstack([v, v.mean(0)]).flatten()


observed = dict(
    T1=np.array(list(res["T1"].values())).flatten(),
    T4=np.array(res["T4"]).flatten(),
    T6=[
        res["T6"][k][0]
        for k in (
            "Shannon",
            "postos",
            "sem CP",
            "sem FF",
            "sem BSOF",
            "sem DEXT",
            "PCA",
            "seletivo",
            "comum",
        )
    ],
    T12=metrics("AUC"),
    T13=metrics("Brier"),
    T14=odds("principal pseudo antecipado posterior"),
    T15=odds("principal porte 2017-19_False 2017-19_True"),
    T16=[
        m[t + "_" + str(a)][k]["OR"]
        for t in ["ganho", "mod"]
        for k in [5, 10]
        for a in (False, True)
    ],
    F1=[r["OR"] for r in res["F1"]],
)
res["confrontos"] = {}
for tab, ref in read(Path(__file__).with_name("referencias.json")).items():
    actual = np.trunc(np.array(observed[tab]) * 10000).astype(int)
    check(len(ref) == len(actual), tab)
    mismatch = np.where(actual != ref)[0]
    res["confrontos"][tab] = dict(
        total=len(ref), diferencas=[[int(j), ref[j], int(actual[j])] for j in mismatch]
    )
print(res["confrontos"])
save(OUT / "01-tabelas.json", res)
