"""Mede a mudança de recorte da RAIS sobre o IVEEM, sem salvar escores."""

import argparse
import csv
import json
from pathlib import Path
from statistics import fmean, median
import openpyxl

from atualizar_bases import REF, autorizado, calcular, externo
from fontes_anuais import CODES, bcb, comex, estoque_estadual, rais, sefa, sha, validar
from validar_painel import load, validate


def contar(p):
    with (p / "rais.csv").open(encoding="utf-8-sig") as fp:
        return {
            (r["codigo_ibge_7d"], int(r["divisao_cnae"])): int(r["vinculos_ativos"])
            for r in csv.DictReader(fp, delimiter=";")
        }


def medir(antes, depois, ano, alvo, tabela):
    # Os dois cenários diferem somente no tratamento de vínculos.
    original, a = rais(antes, ano)
    principal, b = rais(depois, ano)
    meta = autorizado(depois, ano, "rais.csv")
    if ano == 2023:
        validar(
            a["sha256"]
            == next(x["sha256_rais"] for x in REF["anos"] if x["ano"] == ano),
            "edição de 2023",
        )
    else:
        validar(
            autorizado(antes, ano, "rais.csv")["sha256_fonte"] == meta["sha256_fonte"],
            "origem divergente",
        )
    A, B = contar(antes), contar(depois)
    validar(all(A.get(k, 0) >= v for k, v in B.items()), "aumento setorial")
    validar(
        a["estoque"] == meta["ativos_antes"]
        and b["estoque"] == tabela
        and a["estoque"] - b["estoque"] == meta["abandonados"],
        "balanço",
    )
    res = dict(
        ano=ano,
        municipios=len(principal),
        ativos_antes=a["estoque"],
        abandonados=meta["abandonados"],
        estoque_principal=b["estoque"],
        tabela_2_pr=tabela,
        elegiveis_apos_retirar_84=sum(v for (_, d), v in B.items() if d != 84),
        sha256_anterior=a["sha256"],
        sha256_filtrado=b["sha256"],
        sha256_fonte_mte=meta["sha256_fonte"],
    )
    if alvo is None:
        return res
    p = antes if ano == 2023 else depois
    dados = {
        "Comex Stat": comex(p, ano)[0],
        "VAF": sefa(p, ano)[0],
        "BCB": bcb(p, ano)[0],
        "FINBRA/Siconfi": {r[0]: r[3] for r in alvo},
    }
    cidades = sorted(dados["FINBRA/Siconfi"])
    validar(len(alvo) == len(cidades) and set(cidades) <= set(CODES), "grade")
    x, y = [
        calcular(ano, dict(dados, RAIS=base), {}, selecao=cidades)
        for base in (original, principal)
    ]
    ref = {r[0]: r for r in alvo}
    for row in x if ano == 2023 else y:
        validar(
            max(abs(row[i] - ref[row[0]][i]) for i in range(2, 7)) < 1e-10, "reprodução"
        )
    difs = [abs(i[6] - j[6]) for i, j in zip(x, y, strict=True)]
    res["sensibilidade_iveem"] = dict(
        municipios=len(difs),
        acima_de_1e_10=sum(d > 1e-10 for d in difs),
        media_absoluta=fmean(difs),
        mediana_absoluta=median(difs),
        maxima_absoluta=max(difs),
    )
    return res


def comparar(anterior, filtrado, rodada):
    base, cidades = load()
    validate(base, cidades)
    arquivo = rodada / "2025/rais-tabelas.xlsx"
    rel = json.loads((rodada / "fontes.json").read_bytes())
    validar(
        sha(arquivo) == rel["anos"][1]["fontes"]["RAIS"]["sha256_tabelas_mte"],
        "edição da tabela",
    )
    book = openpyxl.load_workbook(
        arquivo, read_only=True, data_only=True, keep_links=False
    )
    try:
        rows = list(
            book["TABELA 2"].iter_rows(max_row=220, max_col=30, values_only=True)
        )
    finally:
        book.close()
    ensaio = rodada / "2024/teste-parcial.json"
    validar(sha(ensaio) == rel["anos"][0]["teste_parcial"]["sha256"], "ensaio")
    alvos = {
        2023: [r for r in base if r[1] == 2023],
        2024: json.loads(ensaio.read_bytes())["linhas"],
        2025: None,
    }
    return dict(
        fonte="MTE, RAIS 2025, Tabela 2, linha Paraná, colunas de 2023 a 2025",
        sha256_tabela=sha(arquivo),
        metodo="Diferenças absolutas com e sem vínculos marcados como abandonados. Mesmos municípios e demais insumos em cada ano, limites fixos. FF histórica em 2023 e DCA bruta no ensaio de 2024. Sem cálculo do IVEEM em 2025.",
        anos=[
            medir(
                anterior / str(y),
                (filtrado if y == 2023 else rodada) / str(y),
                y,
                alvo,
                estoque_estadual(rows, y),
            )
            for y, alvo in alvos.items()
        ],
        publicacao_de_escores=False,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for nome in ("anterior", "filtrado", "rodada"):
        cli.add_argument(nome, type=Path)
    args = cli.parse_args()
    print(
        json.dumps(
            comparar(*map(externo, [args.anterior, args.filtrado, args.rodada])),
            ensure_ascii=False,
            indent=2,
        )
    )
