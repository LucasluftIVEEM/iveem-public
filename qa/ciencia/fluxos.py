"""Tabela mínima para reproduzir cenários de receitas sem baixar o livro completo."""

from reconstruir import ROOT, OUT, read, check, years, sha
import json

panel = {
    (c, y): (ff, index)
    for c, y, _, ff, _, _, index, _ in read(ROOT / "data/iveem.json")
}
rows = {c: [] for c, y in panel if y == 2006}
for y in years:
    ledger = read(ROOT / f"data/receitas/{y}.json")
    for c, out in rows.items():
        if c in ledger.get("meta", {}):
            out.append(None)
            continue
        acc = ledger["accounts"][c]
        vals = []
        for key in ("rc", "rt", "trans"):
            (amount,) = [
                v for i, v in zip(acc[::2], acc[1::2]) if ledger["labels"][i][2] == key
            ]
            check(isinstance(amount, int) and amount >= 0, "centavos")
            vals.append(amount)
        rc, rt, tr = vals
        ff, index = panel[c, y]
        check(rc > 0 and rt + tr <= rc and abs((1 - rt / rc) - ff) < 1e-10, (c, y))
        out.append(vals + [index])
check(sum(r != None for a in rows.values() for r in a) == 7044, "contas")
f = OUT / "08-fluxos.json"
f.write_text(json.dumps(rows, sort_keys=True, separators=(",", ":")) + "\n")
print(sha(f.read_bytes()))
