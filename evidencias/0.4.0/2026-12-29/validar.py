"""Conferência independente da consistência interna deste suplemento. Usar Python 3 sem -O."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent
portal, marie, bases = [root / nome for nome in ("00-portal", "03-marie", "08-bases")]


def ler(path):
    return json.loads(path.read_text(encoding="utf-8"))


def linhas(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


if not __debug__:
    raise SystemExit("Desative a otimização do Python para habilitar as verificações.")

fichas = ler(marie / "marie.json")
itens = fichas["itens"]
matriz = linhas(marie / "03-matriz.csv")
assert len(matriz) == len(itens) == 358 and {r["ID"] for r in matriz} == set(itens)
for r in matriz:
    i = itens[r["ID"]]
    assert (r["Pergunta"], r["Resposta conferida"], r["Parecer técnico"]) == (i["pergunta"], i["resposta"], i["parecer"])
    assert i["referencias"] and all(ref in fichas["fontes"] for ref in i["referencias"])
catalogo = linhas(marie / "catalogo-12-idiomas.csv")
consultas = (marie / "consultas-em-producao.txt").read_text().splitlines()
linguas = set()
for linha in consultas:
    lingua, contagem, erros = linha.split()
    assert contagem == "358" and erros == "[]"
    linguas.add(lingua)
assert len(linguas) == len(consultas) == 12
assert len(catalogo) == 4296
assert {(r["id"], r["idioma"]) for r in catalogo} == {(i, l) for i in itens for l in linguas}
for r in catalogo:
    assert r["pergunta"].strip() and r["resposta"].strip()
    if r["idioma"] == "pt-BR":
        assert all(r[k] == itens[r["id"]][k] for k in ("pergunta", "resposta"))
print("358 pareceres, 4.296 registros de catálogo e 12 resultados por idioma conferidos.")

fiscal = linhas(bases / "cobertura-municipal.csv")
assert len(fiscal) == len({(r["ano"], r["codigo_ibge"]) for r in fiscal}) == 798
oficial, local, github = [ler(bases / arq) for arq in ("fontes.json", "conferencia-local.json", "primeira-execucao-github.json")]
for coleta in (oficial, local, github):
    assert coleta["serie_preservada"] and not coleta["publicacao_autorizada"]
    assert [a["ano"] for a in coleta["anos"]] == [2024, 2025]
assert oficial["anos"] == local["anos"]
for a, b in zip(oficial["anos"], github["anos"]):
    for fonte in ("FINBRA/Siconfi", "Comex Stat", "BCB"):
        assert a["fontes"][fonte]["sha256"] == b["fontes"][fonte]["sha256"]
    f = a["fontes"]["FINBRA/Siconfi"]
    dados = [r for r in fiscal if r["ano"] == str(a["ano"])]
    assert len(dados) == 399
    for coluna, faltas, total in (("par_dca", "lacunas_dca", "municipios"), ("par_rreo", "lacunas_rreo", "rreo")):
        assert {r[coluna] for r in dados} <= {"sim", "não"}
        assert sorted(r["codigo_ibge"] for r in dados if r[coluna] == "não") == sorted(f[faltas])
        assert sum(r[coluna] == "sim" for r in dados) == f[total]
    assert sum(r["par_dca"] == r["par_rreo"] == "sim" for r in dados) == f["pares"]
    print(a["ano"], "DCA", f["municipios"], "RREO", f["rreo"], "ambos", f["pares"])
vaf = ler(bases / "vaf-2024.json")
assert vaf["municipios_conferidos"] == 399 and vaf["valores_divergentes"] == 0
assert {c["sha256_valores"] for c in vaf["capturas"]} == {oficial["anos"][0]["fontes"]["VAF"]["sha256_valores"]}
r = ler(bases / "retrospectiva.json")["retrospectiva"]
assert r["ano"] == 2023 and r["municipios"] == 399 and max(r["erro_maximo"].values()) < r["tolerancia"]
print("Retrospectiva de 2023 abaixo da tolerância. Duas capturas locais de VAF 2024 com valores coincidentes.")
