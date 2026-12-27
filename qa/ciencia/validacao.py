"""Associação externa previamente especificada. Amostragem por região imediata."""

from reconstruir import read, save, ROOT, OUT, check, sha
import numpy as np
from scipy.stats import rankdata, spearmanr


def inputs():
    check(
        sha((OUT / "ibge.json").read_bytes()) == read(OUT / "02-fontes.json")["sha256"],
        "versão IBGE",
    )
    d = read(OUT / "ibge.json")
    ids = sorted(d)
    series = {(c, y): s for c, y, _, _, _, _, s, _ in read(ROOT / "data/iveem.json")}
    g = np.array([d[c]["regiao"] for c in ids])
    check(len(np.unique(g)) == 29 and len(ids) == 399, "cobertura")
    return d, ids, g, np.log(np.array([d[c]["pib"] for c in ids])), series


def test(x, y, g, rng, B=4999):
    rho, p = spearmanr(x, y)

    # Postos médios ponderados pela multiplicidade de cada observação na réplica.
    def ranks(z, W):
        u, i = np.unique(z, return_inverse=True)
        if len(u) < len(z):
            counts = W @ np.eye(len(u))[i]
            return (counts.cumsum(1) - 0.5 * counts)[:, i]
        a = z.argsort()
        return (W[:, a].cumsum(1) - 0.5 * W[:, a])[:, a.argsort()]

    _, ix = np.unique(g, return_inverse=True)
    J = ix.max() + 1
    W = rng.multinomial(J, [1 / J] * J, size=B)[:, ix]
    X, Y = (ranks(z, W) - W.sum(1)[:, None] / 2 for z in (x, y))
    draws = (W * X * Y).sum(1) / np.sqrt((W * X**2).sum(1) * (W * Y**2).sum(1))
    sample = np.repeat(np.arange(len(x)), W[0])
    check(
        abs(draws[0] - spearmanr(x[sample], y[sample]).statistic) < 1e-10,
        "postos bootstrap",
    )
    return dict(
        rho=rho,
        p_iid=p,
        IC95_regional=np.quantile(draws, [0.025, 0.975]).tolist(),
        p_bootstrap_centrado=(1 + int((abs(draws - rho) >= abs(rho)).sum())) / (B + 1),
    )


if __name__ == "__main__":
    d, ids, g, z, panel = inputs()
    rng = np.random.default_rng(20261227)
    results = []
    for yr in (2019, 2015, 2022, 2010):
        x = np.array([panel[c, yr] for c in ids])
        outcome = (
            z[:, yr - 2006] - z[:, yr - 2005]
            if yr != 2010
            else np.log([d[c]["pop2010_comp"] / d[c]["pop2022"] for c in ids])
        )
        results.append(
            dict(
                inicio=yr,
                fim=yr + 1 if yr != 2010 else 2022,
                variavel="PIB" if yr != 2010 else "população",
                n=len(x),
                **test(x, outcome, g, rng)
            )
        )
    q = 0
    for j, r in enumerate(sorted(results[:3], key=lambda r: r["p_bootstrap_centrado"])):
        q = min(1, max(q, r["p_bootstrap_centrado"] * (3 - j)))
        r["p_Holm"] = q
    save(
        OUT / "02-validacao.json",
        dict(semente=20261227, replicas=4999, grupos=29, resultados=results),
    )
    print(results)
