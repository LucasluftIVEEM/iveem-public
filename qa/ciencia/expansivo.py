"""Publica exclusivamente escores experimentais agregados para testes históricos."""

import sys, json
from reconstruir import read, check, Path, OUT, years

rows = read(Path(sys.argv[1]))
d = {}
for c, t, *r in rows:
    if c not in d:
        d[c] = []
    check(t == 2006 + len(d[c]), "ordem")
    d[c].append(round(r[11], 12) if r[7] == "direta" and r[11] != None else None)
check(len(d) == 399 and all(len(a) == 18 for a in d.values()), "cobertura")
(OUT / "04-expansivo.json").write_text(json.dumps(d, separators=(",", ":")) + "\n")
