"""Confere os arquivos originais deste suplemento com Python 3, sem rede."""

from pathlib import Path
import hashlib
import csv
import json

if not __debug__:
    raise SystemExit("Execute sem -O.")
d = Path(__file__).resolve().parent
cob, ctl, qa = [d / k for k in ["01-cobertura", "02-controles", "03-testes"]]


def ler(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


for line in (d / "SHA256SUMS.txt").read_text().splitlines():
    digest, file = line.split("  ", 1)
    assert sha(d / file) == digest, file
print("Integridade dos arquivos verificada.")
rel = ler(cob / "fontes.json")
assert rel["ultimo_oficial"] == 2023 and rel["serie_preservada"] is True
assert rel["publicacao_autorizada"] is False and "candidata" not in rel
assert rel["em_curso"]["entra_no_calculo"] is False
assert (
    rel["em_curso"]["ano"] == 2026
    and rel["em_curso"]["primeira_tentativa"] == "2027-01-05"
)
assert (
    rel["em_curso"]["Comex Stat"]["meses"] == 11
    and rel["em_curso"]["BCB"]["cotacoes"] == 247
)
ra = ler(ctl / "rais.json")["anos"]
assert [r["ano"] for r in ra] == [2023, 2024, 2025]
for r in ra:
    assert (
        r["ativos_antes"] - r["abandonados"]
        == r["estoque_principal"]
        == r["tabela_2_pr"]
    )
    assert r["municipios"] == 399
r23 = ler(ctl / "recalculo-2023.json")
assert r23["candidata"]["historico_alterado"] == 0
assert r23["anos"][0]["fontes"]["RAIS"]["sha256"] == ra[0]["sha256_anterior"]
assert max(r23["retrospectiva"]["erro_maximo"].values()) < 1e-10
print("Totais da RAIS, recálculo da edição de referência e calendário conferidos.")
with (cob / "cobertura-fiscal.csv").open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f, delimiter=";"))
assert len(rows) == len({(r["ano"], r["codigo_ibge"]) for r in rows}) == 798
for i, ano in enumerate([2024, 2025]):
    x = rel["anos"][i]
    assert x["ano"] == ano and x["situacao"] == "incompleto"
    s = x["fontes"]["FINBRA/Siconfi"]
    pit = ler(ctl / "confronto-pit.json")["anos"][i]
    t = ler(ctl / "triagem-fiscal.json")["anos"][i]
    subset = [r for r in rows if int(r["ano"]) == ano]
    assert len(subset) == len(pit["sha256_zip"]) == pit["conferidos"] == 399
    assert all(
        r["par_pit_consolidado"] == "sim" and r["pit_usado_em_substituicao"] == "não"
        for r in subset
    )
    assert set(pit["sha256_zip"]) == {r["codigo_ibge"] for r in subset}
    for key, k in [("par_dca_bruta", "lacunas_dca"), ("par_rreo", "lacunas_rreo")]:
        assert sorted(r["codigo_ibge"] for r in subset if r[key] == "não") == sorted(
            s[k]
        )
    assert len(s["lacunas_dca"]) == x["pit"]["conferidos"] == 399 - s["municipios"]
    assert pit["sha256_conferencia"] == s["sha256"] == t["sha256_fiscal"]
    assert t["comparacoes"] == s["pares"]
    assert x["fontes"]["RAIS"]["sha256"] == ra[i + 1]["sha256_filtrado"]
    assert x["fontes"]["RAIS"]["estoque"] == ra[i + 1]["estoque_principal"]
    print(
        ano,
        s["municipios"],
        "pares DCA,",
        s["rreo"],
        "RREO,",
        pit["conferidos"],
        "PIT.",
    )
a = ler(ctl / "ensaio-2024.json")
b = ler(ctl / "cenario-pit.json")
assert a["municipios"] == b["diferenca_iveem_em_relacao_a_dca"]["pares"] == 397
assert max(a["erro_maximo"].values()) < a["tolerancia"] == 1e-10
assert (
    not a["publicacao_autorizada"]
    and not b["candidata"]
    and not b["publicacao_de_escores"]
)
assert (
    a["sha256_ensaio"]
    == b["sha256_ensaio_dca"]
    == rel["anos"][0]["teste_parcial"]["sha256"]
)
assert b["sha256_controle_pit"] == sha(ctl / "confronto-pit.json")
assert "teste_parcial" not in rel["anos"][1]
assert ler(qa / "validacao-painel.txt")["falhas_simuladas_detectadas"] == 15
assert "Ran 27 tests" in (qa / "27-testes.txt").read_text()
assert (qa / "27-testes.txt").read_text().strip().endswith("OK")
files = [
    l.split(" ", 1)
    for l in (qa / "https.txt").read_text().splitlines()
    if len(l.split(" ", 1)[0]) == 64
]
assert len(files) == 30 and dict((name, h) for h, name in files)[
    "verificacao/fontes.json"
] == sha(cob / "fontes.json")
assert all(r["conclusion"] == "success" for r in ler(qa / "acoes-publicas.json"))
print("Ensaios, verificações do site e resultados das execuções conferidos.")
