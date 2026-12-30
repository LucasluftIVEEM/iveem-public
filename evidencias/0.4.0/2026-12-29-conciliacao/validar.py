"""Confere a integridade e os resultados agregados da revisão. Usar Python 3.10+."""

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

if not __debug__:
    raise SystemExit("Execute sem -O.")
d = Path(__file__).resolve().parent
contas, rais, testes = [d / k for k in ["01-contas", "02-rais", "03-testes"]]


def ler(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


for l in (d / "SHA256SUMS.txt").read_text().splitlines():
    digest, arq = l.split("  ", 1)
    assert sha(d / arq) == digest, arq
print("Integridade dos arquivos confirmada.")
rep = ler(contas / "fontes.json")
assert (
    rep["ultimo_oficial"] == 2023
    and rep["serie_preservada"]
    and not rep["publicacao_autorizada"]
)
assert rep["candidata"] == dict(ate=2024, novas_linhas=399, historico_alterado=0)
assert rep["em_curso"]["ano"] == 2026 and not rep["em_curso"]["entra_no_calculo"]
assert [r["situacao"] for r in rep["anos"]] == ["revisao", "incompleto"]
assert rep["anos"][1]["fontes"]["VAF"]["motivo"] == "sem_definitivo"
fiscal = ler(contas / "fiscal.json")
csv_path = contas / "decisoes.csv"
assert sha(csv_path) == fiscal["sha256_decisoes"]
with csv_path.open(encoding="utf-8-sig") as fp:
    linhas = list(csv.DictReader(fp, delimiter=";"))
assert len(linhas) == 798 and len({(r["ano"], r["codigo_ibge"]) for r in linhas}) == 798
assert len({r["codigo_ibge"] for r in linhas}) == 399
assert Counter(r["origem"] for r in linhas) == dict(dca=775, rreo=16, tce=7)
for ano, rev in zip(rep["anos"], fiscal["anos"], strict=True):
    assert ano["ano"] == rev["ano"]
    s = ano["fontes"]["FINBRA/Siconfi"]
    reg = [r for r in linhas if int(r["ano"]) == ano["ano"]]
    assert len(reg) == s["conciliados"] == 399
    assert Counter(r["origem"] for r in reg) == s["origens"] == rev["origens"]
    assert Counter(r["decisao"] for r in reg) == rev["decisoes"]
    assert rev["sha256_ff"] == s["sha256_ff"] and s["sha256_decisoes"] == sha(csv_path)
    assert [r["codigo_ibge"] for r in reg if r["dca"] == "0"] == s["lacunas_dca"]
    for r in reg:
        assert r["decisao"].split("_")[0] == r["origem"]
        assert r[r["origem"] if r["origem"] != "tce" else "pit"] == "1"
        assert (r["origem"] == "tce") == (r["dca"] == r["rreo"] == "0")
        assert bool(r["ajuste_rreo"]) == (r["origem"] == "rreo")
ded = ler(contas / "deducoes.json")
assert Counter(r["saldo_apos_deducoes"] for r in ded) == dict(zero=5, negativo=1)
assert {(r["codigo_ibge"], r["ano"]) for r in ded} == {
    (r["codigo_ibge"], int(r["ano"]))
    for r in linhas
    if r["liquida_nao_calculavel"] == "1"
}
consulta = ler(contas / "reconsulta.json")
assert len(consulta["tesouro"]) == 84 and all(
    t["mesmo_hash"] and t["mesmo_par"] for t in consulta["tesouro"]
)
for cap, ref in zip(
    consulta["pit"], ler(contas / "confronto-pit.json")["anos"], strict=True
):
    assert cap["ano"] == ref["ano"] and all(
        ref["sha256_zip"][c] == v for c, v in cap["sha256_zip"].items()
    )
assert sum(len(r["sha256_zip"]) for r in consulta["pit"]) == 13
print(
    "798 decisões, 84 reconsultas do Tesouro, 13 pares do PIT e seis avisos conferidos."
)
comp = ler(rais / "comparabilidade.json")
mte = {r["ano"]: r for r in ler(rais / "rais.json")["anos"]}
assert [r["ano"] for r in comp["anos"]] == list(range(2022, 2026))
for r in comp["anos"]:
    ano = r["ano"]
    controle = ler(rais / "recontagem" / f"rais-{ano}.json")
    assert all(v == r[k] for k, v in controle.items())
    assert r["original"]["total"] == r["ativos"] and r["original"]["municipios"] == 399
    assert r["sem_divisao"] == r["fora_do_catalogo"] == r["divisoes_discordantes"] == 0
    if ano == 2022:
        assert (
            r["principal"] is None
            and r["abandonados"] is None
            and r["ativos"] == 3461341
        )
        continue
    assert (
        r["ativos"] - r["abandonados"]
        == r["principal"]["total"]
        == mte[ano]["tabela_2_pr"]
    )
    assert (
        r["principal"]["municipios"] == 399
        and r["sha256_fonte"] == mte[ano]["sha256_fonte_mte"]
    )
    assert r["sha256_agregado_principal"] == mte[ano]["sha256_filtrado"]
assert comp["contrastes"]["variacao_mista_nao_usar"]["sentido_distinto"] == 14
assert comp["contrastes"]["variacao_todos"]["sentido_distinto"] == 6
dec = ler(contas / "decimal-2024.json")
hist = ler(testes / "comparacao-estrutural.json")
assert (
    hist["historico_alterado"] == 0
    and hist["novas_linhas"] == 399
    and not hist["publicacao_autorizada"]
)
assert (
    hist["sha256_candidato"]
    == rep["sha256_candidata"]
    == comp["sha256_candidata"]
    == dec["sha256_candidata"]
)
assert (
    dec["municipios"] == 399
    and max(dec["erro_maximo"].values()) < dec["tolerancia"] == 1e-10
)
print(
    "Quatro matrizes de ativos, três estoques principais e controles da candidata de 2024 conferidos."
)
assert "Ran 36 tests" in (testes / "testes.txt").read_text() and (
    testes / "testes.txt"
).read_text().strip().endswith("OK")
site = ler(testes / "consulta-municipal.json")
assert (
    site["registros"] == 798
    and site["avisos"] == 6
    and not site["diferencas"]
    and not site["erros_javascript"]
)
axe = [json.loads(l) for l in (testes / "axe.jsonl").read_text().splitlines()]
assert len(axe) == 3 and all(
    not r["violacoes"] and not r["transbordamento"] for r in axe
)
run = ler(testes / "acoes-publicas.json")
assert len(run) == 6 and all(
    r["head_sha"] == "762af9072f00d48c12ed51dc9a07f0988e34a213"
    and r["conclusion"] == "success"
    for r in run
)
print(
    "Consulta municipal, acessibilidade automatizada e seis execuções do GitHub conferidas."
)
