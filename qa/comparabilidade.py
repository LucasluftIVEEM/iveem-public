"""Confere matrizes de emprego e compara variações do IVEEM com o mesmo recorte."""

import argparse
import json
from pathlib import Path
from statistics import fmean, median

from atualizar_bases import REF, calcular, externo, salvar, autorizado
from conciliacao_fiscal import guardar_csv, ler
from fontes_anuais import CODES, bcb, comex, rais, sefa, sha, validar
from ponte_rais import contar
from revisar_rais import assinatura
from validar_painel import ROOT, load, validate

EPS = 1e-10


def diferencas(xs):
    a = list(map(abs, xs))
    return dict(
        n=len(a),
        acima_de_1e_10=sum(x > EPS for x in a),
        media_absoluta=fmean(a),
        mediana_absoluta=median(a),
        maxima_absoluta=max(a),
    )


def sentido(x):
    return int(x > EPS) - int(x < -EPS)


def revisar(anterior, filtrado, rodada, controle, out):
    base, cidades = load()
    validate(base, cidades)
    doc = ler(rodada / "fontes.json")
    hist = {r["ano"]: r for r in REF["anos"]}
    ensaio = rodada / "candidato.json"
    validar(
        doc["serie_preservada"]
        and doc["candidata"] == dict(ate=2024, novas_linhas=399, historico_alterado=0)
        and not doc["publicacao_autorizada"]
        and sha(ensaio) == doc["sha256_candidata"],
        "versão da candidata",
    )
    linhas = ler(ensaio)
    validar([r for r in linhas if r[1] <= 2023] == base, "preservação integral")
    fonte = {r["ano"]: r for r in ler(ROOT / "verificacao/rais.json")["anos"]}
    resumo = []
    serie = {}
    for y in range(2022, 2026):
        prova = ler(controle / f"rais-{y}.json")
        pa = anterior / str(y)
        validar(
            prova["ano"] == y and prova["original"] == assinatura(contar(pa)),
            "matriz de ativos",
        )
        validar(
            prova["fora_do_catalogo"]
            == prova["divisoes_discordantes"]
            == prova["sem_divisao"]
            == 0
            and prova["ativos"] == prova["original"]["total"]
            and prova["original"]["municipios"] == len(CODES)
            and prova["indicador_abandono"] == (y >= 2023),
            "conflito CNAE",
        )
        if y <= 2023:
            validar(sha(pa / "rais.csv") == hist[y]["sha256_rais"], "matriz histórica")
        prova["sha256_agregado_original"] = sha(pa / "rais.csv")
        resumo.append(prova)
        if y == 2022:
            continue
        pb = (filtrado if y == 2023 else rodada) / str(y)
        tab = fonte[y]
        validar(
            prova["principal"] == assinatura(contar(pb))
            and prova["principal"]["total"] == tab["tabela_2_pr"],
            "matriz principal",
        )
        validar(
            prova["sem_divisao"] == 0
            and prova["ativos"] - prova["abandonados"] == tab["tabela_2_pr"],
            "totais",
        )
        validar(
            prova["sha256_fonte"]
            == tab["sha256_fonte_mte"]
            == autorizado(pb, y, "rais.csv")["sha256_fonte"],
            "arquivo do MTE",
        )
        validar(
            sha(pa / "rais.csv") == tab["sha256_anterior"]
            and sha(pb / "rais.csv") == tab["sha256_filtrado"],
            "agregados",
        )
        prova["sha256_agregado_principal"] = sha(pb / "rais.csv")
        todos, principal = [rais(p, y)[0] for p in (pa, pb)]
        prova["diferencas_municipais"] = {
            nome: diferencas(todos[c][i] - principal[c][i] for c in CODES)
            for i, nome in enumerate(("CP", "BSOF", "ESE"))
        }
        if y == 2025:
            continue
        alvo = {r[0]: r for r in linhas if r[1] == y}
        p = pa if y == 2023 else pb
        dados = {
            "Comex Stat": comex(p, y)[0],
            "BCB": bcb(p, y)[0],
            "VAF": sefa(p, y)[0],
            "FINBRA/Siconfi": {c: r[3] for c, r in alvo.items()},
        }
        for k, jobs in enumerate([todos, principal]):
            s = calcular(y, dict(dados, RAIS=jobs), {})
            if (k, y) in [(0, 2023), (1, 2024)]:
                validar(
                    all(
                        abs(r[j] - alvo[r[0]][j]) < EPS for r in s for j in range(2, 7)
                    ),
                    "não reproduziu o painel ou a candidata",
                )
            serie[y, k] = {r[0]: r[6] for r in s}
        prova["diferencas_municipais"]["IVEEM"] = diferencas(
            serie[y, 0][c] - serie[y, 1][c] for c in CODES
        )
    saida = []
    for c in CODES:
        a, b, d, e = [serie[y, k][c] for y in (2023, 2024) for k in (0, 1)]
        saida.append(
            dict(
                uso="REVISÃO INTERNA",
                codigo_ibge=c,
                municipio=cidades[c],
                todos_2023=a,
                principal_2023=b,
                todos_2024=d,
                principal_2024=e,
                variacao_principal=e - b,
                variacao_todos=d - a,
                variacao_mista_nao_usar=e - a,
            )
        )
    out = externo(out)
    out.mkdir(mode=0o700, exist_ok=False)
    guardar_csv(out / "ponte-interna.csv", saida)
    ref = "variacao_principal"
    contrastes = {}
    for k in ["variacao_todos", "variacao_mista_nao_usar"]:
        contrastes[k] = dict(
            **diferencas(r[k] - r[ref] for r in saida),
            sentido_distinto=sum(sentido(r[k]) != sentido(r[ref]) for r in saida),
        )
    res = dict(
        anos=resumo,
        regra="Preservar a série original. Variação 2023–2024 pelo estoque principal nos dois anos. Não comparar diretamente a candidata filtrada e a referência sem filtro. Sem retroação do indicador aos anos anteriores.",
        referencia_variacao="principal_2024 menos principal_2023",
        tolerancia=EPS,
        contrastes=contrastes,
        sha256_candidata=sha(ensaio),
        sha256_ponte=sha(out / "ponte-interna.csv"),
        publicacao_de_escores=False,
    )
    salvar(out / "comparabilidade.json", res)
    return res


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for k in ("anterior", "filtrado", "rodada", "controle", "saida"):
        cli.add_argument(k, type=Path)
    a = cli.parse_args()
    print(revisar(a.anterior, a.filtrado, a.rodada, a.controle, a.saida)["contrastes"])
