"""Recalcula descritivas e robustez diretamente da matriz pública, sem insumos privados."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import rankdata, spearmanr
from scipy.special import xlogy

ROOT = Path(__file__).resolve().parents[1]
rows = json.loads((ROOT / "data/iveem.json").read_bytes())
ref = json.loads((ROOT / "ciencia/01-tabelas.json").read_bytes())
complete = [r for r in rows if r[6] is not None]
A = np.array([r[2:6] for r in complete])
s = A.mean(axis=1)
assert len(rows) == 7182 and len(complete) == 7179
np.testing.assert_allclose(s, [r[6] for r in complete], rtol=0, atol=1e-10)
assert np.isfinite(A).all() and np.all((A >= 0) & (A <= 1))

for year in range(2006, 2024):
    x = np.array([r[6] for r in complete if r[1] == year])
    assert len(x) == (396 if year == 2008 else 399)
    actual = [x.mean(), x.std(ddof=1), x.min(), x.max(), np.ptp(x)]
    np.testing.assert_allclose(actual, ref["T1"][str(year)], rtol=0, atol=1e-10)
np.testing.assert_allclose(spearmanr(A).statistic, ref["T4"], rtol=0, atol=1e-6)
P = A / A.sum(axis=0)
w = 1 + xlogy(P, P).sum(axis=0) / np.log(len(P))
w /= w.sum()
np.testing.assert_allclose(w, ref["pesos_Shannon"], rtol=0, atol=1e-10)

Z = (A - A.mean(axis=0)) / A.std(axis=0)
e, U = np.linalg.eigh(Z.T @ Z / len(Z))
np.testing.assert_allclose(e[-1] / 4, ref["PCA_variancia"], rtol=0, atol=1e-10)
scaled = (A - A.min(axis=0)) / np.ptp(A, axis=0)
alternatives = {
    "Shannon": A @ w,
    "postos": rankdata(A, axis=0).mean(axis=1),
    "PCA": Z @ abs(U[:, -1]),
    "seletivo": (scaled[:, :3].sum(axis=1) + A[:, 3]) / 4,
    "comum": scaled.mean(axis=1),
}
for i, name in enumerate(("CP", "FF", "BSOF", "DEXT")):
    alternatives["sem " + name] = np.delete(A, i, axis=1).mean(axis=1)


def quintile(x):
    return np.ceil(5 * (rankdata(x) - 0.5) / len(x)).astype(int)


q = quintile(s)
out = {}
for name, v in alternatives.items():
    d = abs(q - quintile(v))
    result = [float(spearmanr(s, v).statistic),
              float((d == 0).mean()), float((d <= 1).mean())]
    expected = ref["T6"][name]
    # A referência foi calculada em uma reconstrução com diferenças de ponto
    # flutuante sub-1e-15. Empates e fronteiras de quintil são sensíveis.
    assert abs(result[0] - expected[0]) <= 1e-6, (name, result, expected)
    assert max(abs(a-b) for a,b in zip(result[1:], expected[1:])) <= 1/len(s) + 1e-12, (name, result, expected)
    out[name] = {"publico": result, "referencia": expected,
                 "diferenca": [a-b for a,b in zip(result, expected)]}

print(json.dumps({"n": len(s), "descritivas_anuais": 18, "pesos_Shannon": w.tolist(),
                  "PCA_variancia": float(e[-1]/4), "robustez": out,
                  "nota": "Teste com matriz pública; não reexecuta a extração RAIS/VAF nem identifica causalidade."},
                 ensure_ascii=False, indent=2))
