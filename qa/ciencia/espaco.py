"""Tabela 3. Malha PR 2022 do IBGE, sem arquivos de pesos herdados."""

import io, json, hashlib, sys, zipfile
from pathlib import Path
import numpy as np
import shapefile, shapely
from shapely.geometry import shape
from pyproj import Transformer
from collections import defaultdict

src = Path(sys.argv[1])
base = Path(__file__).resolve().parents[2]
p = shapefile.Reader(str(src))
cities = sorted(
    [
        (s.record["CD_MUN"], shape(s.shape.__geo_interface__))
        for s in p.iterShapeRecords()
    ]
)
panel = {
    (r[0], r[1]): r[6] for r in json.loads((base / "data/iveem.json").read_bytes())
}
if len(cities) != 399:
    raise ValueError("malha incompleta")
queen, rook = defaultdict(set), defaultdict(set)
vertex, edge = defaultdict(list), defaultdict(list)
xy = []
proj = Transformer.from_crs(4674, 5880, always_xy=True)
for i, (c, g) in enumerate(cities):
    pt = shapely.transform(g, proj.transform, interleaved=False).centroid
    xy.append([pt.x, pt.y])
    for poly in shapely.get_parts(g):
        for ring in shapely.get_rings(poly):
            ring_pts = list(ring.coords)
            for a, b in zip(ring_pts, ring_pts[1:]):
                vertex[a].append(i)
                if a != b:
                    edge[tuple(sorted([a, b]))].append(i)
for links, store in [(vertex, queen), (edge, rook)]:
    for s in links.values():
        if len(s) > 1:
            for i in set(s):
                store[i].update(set(s) - {i})


def knn(k):
    dist = np.linalg.norm(np.array(xy)[:, None, :] - np.array(xy), axis=2)
    return {i: row[1 : k + 1] for i, row in enumerate(dist.argsort())}


v = np.array([[panel[c, 2006], panel[c, 2023]] for c, g in cities])
v = np.column_stack((v, v[:, 1] - v[:, 0]))
v -= v.mean(0)
n = len(v)
runs = 9999
seed = 20260813
idx = np.arange(n)
P = np.random.default_rng(seed).permuted(np.tile(idx, (runs, 1)), axis=1)
ans = dict(
    malha="https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/PR/PR_Municipios_2022.zip",
    sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
    permutações=runs,
    semente=seed,
    matrizes={},
)
for label, graph in [
    ("Queen", queen),
    ("Rook", rook),
    ("1-NN", knn(1)),
    ("5-NN", knn(5)),
    ("10-NN", knn(10)),
]:
    if min(len(graph[i]) for i in idx) < 1:
        raise ValueError("isolamento")
    x, y, w = np.array(
        [(i, j, 1 / len(graph[i])) for i in idx for j in sorted(graph[i])]
    ).T
    x, y = x.astype(int), y.astype(int)
    out = {"arcos": len(x)}
    for key, z in zip(["2006", "2023", "delta"], v.T):

        def moran(A):
            return np.sum(A[..., x] * A[..., y] * w, axis=-1) / (z @ z)

        observed = moran(z)
        null = np.concatenate([moran(z[q]) for q in np.array_split(P, 50)])
        count = int(np.sum(abs(null + 1 / (n - 1)) >= abs(observed + 1 / (n - 1))))
        out[key] = [float(observed), (1 + count) / (1 + runs)]
    ans["matrizes"][label] = out
    print(label, out)
(base / "ciencia/01-espaco.json").write_text(
    json.dumps(ans, indent=2, ensure_ascii=False) + "\n"
)
