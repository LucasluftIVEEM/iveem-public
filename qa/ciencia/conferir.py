"""Verificações sem rede dos resultados da edição científica 0.4.0."""

from reconstruir import ROOT, OUT, check, read, sha
from lxml import html
from urllib.parse import urlparse
from collections import Counter
import csv

a = read(OUT / "01-reconstrucao.json")
check(
    sum(q["cotacoes"] for q in a["anos"]) == 4517
    and sum(q["linhas_PR"] for q in a["anos"]) == 1237797,
    "insumos",
)
for col, r in a["comparacoes"].items():
    check(
        r["maximo"] < 1e-10
        and r["fora"] == 0
        and r["n"] == (7182 if col == "FF" else 7179),
        col,
    )
b = read(OUT / "01-tabelas.json")["confrontos"]
check(
    sum(r["total"] for r in b.values()) == 243
    and not any(r["diferencas"] for r in b.values()),
    "monografia",
)
spatial = read(OUT / "01-espaco.json")["matrizes"]
check(
    len(spatial) == 5
    and all(x["delta"][1] > 0.33 and x["2023"][1] < 0.001 for x in spatial.values()),
    "Moran",
)
for f in ["ibge.json", "08-fluxos.json"]:
    check(
        sha((OUT / f).read_bytes()) in (OUT / "ciencia.js").read_text(),
        "hash do navegador " + f,
    )
d = read(OUT / "02-validacao.json")["resultados"]
check(
    [round(r["rho"], 4) for r in d] == [-0.234, -0.1208, -0.1296, 0.4793]
    and abs(d[0]["p_Holm"] - 0.0078) < 1e-8,
    "validação externa",
)
check(len(read(OUT / "03-semantica.json")) == 12, "idiomas")
r = read(OUT / "04-tempo.json")
check(
    len(r["previsao"]) == 8
    and sum(a["teste"] for a in r["previsao"]) == 3106
    and abs(r["incremento"]["delta_MAE"] - 0.00383206) < 1e-6,
    "teste temporal",
)
with (OUT / "05-vizinhos.csv").open() as f:
    checks = list(csv.DictReader(f, delimiter=";"))
    check(
        len(checks) == 1197 and all(r["ibge"] != r["vizinho"] for r in checks),
        "vizinhos",
    )
check(len(read(OUT / "06-portal.json")["results"]) == 17, "axe")
check(len(read(OUT / "07-pre-deposito.json")["registros"]) == 2, "referências")
r = read(OUT / "08-testes.json")
check(r["cenarios_receitas"] + r["cenarios_vab"] == 222507, "laboratório")
ref = read(OUT / "09-bootstrap.json")
audit = read(OUT / "09-rechecagem.json")
check(
    audit["particoes_identicas"]
    and audit["n"] == ref["n"] == 1197
    and audit["municipios"] == 399
    and audit["imediatas"] == 29,
    "cobertura regional",
)
check(
    audit["semente"] == ref["semente"] == 20260813
    and audit["sha256_api"] == ref["insumos"]["ibge_resposta"],
    "identificação do teste",
)
check(
    sorted(audit["ordem_ibge_por_id_historico_413_a_451"]) == list(range(41001, 41040)),
    "ordem dos 39 grupos",
)
check(len(audit["resultados"]) == len(ref["resultado"]) == 6, "seis contrastes")
check(
    {(r["grupo"], r["limiar"]) for r in audit["resultados"]}
    == {(g, k) for g in ["microrregiao", "regiao_imediata"] for k in [0, 5, 10]},
    "abrangência da Tabela 11",
)
for old, new in zip(ref["resultado"], audit["resultados"]):
    check(all(old[k] == new[k] for k in ("grupo", "limiar")), "grupo e limiar")
    check(new["historico_4999"]["K"] == old["K"], "contagem histórica")
    for field, key, B in [
        ("historico_4999", "p_monografia", 4999),
        ("ibge_4999", "p_codigos_IBGE", 4999),
        ("ibge_499999", "p_IBGE_B499999", 499999),
    ]:
        v = new[field]
        check(
            0 <= v["K"] <= B and v["p"] == (v["K"] + 1) / (B + 1) == old[key], "valor-p"
        )
check(
    sha((OUT / "relatorio.pdf").read_bytes())
    == "1608d7af7ff08736cabb4cd3ee6dc32883a4cddefddf31ff7fe2dbddd0a7604e",
    "PDF de referência histórica",
)
for file in ["index.html", "relatorio.html"]:
    dom = html.parse(OUT / file)
    for ref in dom.xpath("//@src | //@href"):
        parsed = urlparse(ref)
        if parsed.netloc:
            continue
        target = (
            ROOT / parsed.path.lstrip("/")
            if parsed.path.startswith("/")
            else OUT / parsed.path if parsed.path else OUT / file
        )
        if target.is_dir():
            target = target / "index.html"
        check(target.is_file(), ref)
        if parsed.fragment and target.parent == OUT:
            check(html.parse(target).xpath("//*[@id=$id]", id=parsed.fragment), ref)
    check(not any(k > 1 for k in Counter(dom.xpath("//@id")).values()), "IDs")
print("Oito estudos, cobertura, vínculos, arquivos e cálculos conferidos.")
