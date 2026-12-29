"""Cenário fiscal de 2024 com o PIT integral. Não produz uma série candidata."""

import argparse
import csv
import json
from pathlib import Path
from statistics import fmean, median

from atualizar_bases import calcular, externo, autorizado
from fontes_anuais import (
    CODES,
    bcb,
    comex,
    rais,
    sefa,
    sha,
    validar,
    edicao_mte,
    conciliar_rais,
)
from pit_anual import conferir
from validar_painel import ROOT, catalog


def ler(p):
    return json.loads(p.read_bytes())


def comparar(linhas, base, pares):
    deltas = []
    validar([r[0] for r in linhas] == CODES == sorted(pares), "grade do cenário")
    for r in linhas:
        c, ano, cp, ff, bs, de, idx, _ = r
        rc, rt = pares[c]
        validar(
            ano == 2024
            and rc > 0
            and 0 <= rt <= rc
            and abs(ff - (rc - rt) / rc) < 1e-10,
            "conta PIT",
        )
        validar(abs(idx - (cp + bs + de + ff) / 4) < 1e-10, "média")
        if c in base:
            d = base[c]
            validar(all(r[i] == d[i] for i in [0, 1, 2, 4, 5]), "diferença fora da FF")
            validar(
                abs((idx - d[6]) - (ff - d[3]) / 4) < 1e-10, "diferença não explicada"
            )
            deltas.append(abs(idx - d[6]))
    validar(len(deltas) == len(base) > 0, "amostra comum")
    return dict(
        pares=len(deltas),
        media_absoluta=fmean(deltas),
        mediana_absoluta=median(deltas),
        maxima_absoluta=max(deltas),
        acima_de_0005=sum(d > 0.005 for d in deltas),
    )


def cenario(rodada, pit, saida=None):
    p = rodada / "2024"
    registro = ler(rodada / "fontes.json")["anos"][0]
    fontes = registro["fontes"]
    validar(
        registro["ano"] == 2024
        and registro["situacao"] == "incompleto"
        and registro["teste_parcial"]["publicacao_autorizada"] is False,
        "edição",
    )
    t = p / "teste-parcial.json"
    validar(sha(t) == registro["teste_parcial"]["sha256"], "ensaio DCA")
    bruto = ler(t)
    base = {r[0]: r for r in bruto["linhas"]}
    validar(
        bruto["oficial"] is False
        and len(base) == len(bruto["linhas"]) == registro["teste_parcial"]["municipios"]
        and sorted(set(CODES) - set(base))
        == sorted(bruto["sem_par_dca"])
        == sorted(fontes["FINBRA/Siconfi"]["lacunas_dca"]),
        "DCA",
    )
    dados = {}
    for k, fn in [("BCB", bcb), ("VAF", sefa), ("RAIS", rais), ("Comex Stat", comex)]:
        dados[k], meta = fn(p, 2024)
        validar(
            fontes[k]["estado"] == "conferida"
            and meta["sha256"] == fontes[k]["sha256"],
            "insumo",
        )
        if k == "RAIS":
            meta.update(autorizado(p, 2024, "rais.csv"))
            conciliar_rais(meta, edicao_mte(2024, p))
    pares, resumo = conferir(pit, 2024, CODES)
    ref = ler(ROOT / "verificacao/confronto-pit.json")["anos"][0]
    validar(resumo["sha256_zip"] == ref["sha256_zip"] and sorted(pares) == CODES, "PIT")
    dados["FINBRA/Siconfi"] = {c: 1 - rt / rc for c, (rc, rt) in pares.items()}
    flags = {c: ["EXPERIMENTAL_PIT", "RAIS_ESOCIAL"] for c in CODES}
    linhas = calcular(2024, dados, flags)
    controle = comparar(linhas, base, pares)
    validar(
        controle["acima_de_0005"] == ref["dca"]["diferenca_ff_acima_de_002"],
        "controle de limiar",
    )
    if saida:
        nomes = catalog()
        with externo(saida).open("x", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(
                [
                    "uso",
                    "ano",
                    "codigo_ibge",
                    "municipio",
                    "cp",
                    "ff_pit",
                    "bsof",
                    "dext",
                    "iveem_cenario_pit",
                    "par_dca",
                ]
            )
            for c, ano, *val, _ in linhas:
                w.writerow(
                    [
                        "SIMULAÇÃO PIT INTEGRAL · NÃO OFICIAL",
                        ano,
                        c,
                        nomes[c],
                        *val,
                        "sim" if c in base else "não",
                    ]
                )
    return dict(
        ano=2024,
        municipios=len(linhas),
        oficial=False,
        candidata=False,
        publicacao_de_escores=False,
        metodo="Teste de sensibilidade com a FF calculada pelas contas 5020 e 5030 do PIT consolidado de dezembro em todos os municípios. Sem mistura de fontes fiscais. Os demais insumos e limites são os mesmos do ensaio com DCA bruta.",
        limite="O PIT e a DCA têm perímetros contábeis distintos. A diferença entre cenários não mede o erro de uma das fontes. Os dois municípios sem DCA ficam fora da comparação.",
        diferenca_iveem_em_relacao_a_dca=controle,
        sha256_ensaio_dca=sha(t),
        sha256_controle_pit=sha(ROOT / "verificacao/confronto-pit.json"),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("rodada", type=Path)
    cli.add_argument("pit", type=Path)
    cli.add_argument("--revisao", type=Path)
    a = cli.parse_args()
    print(
        json.dumps(
            cenario(externo(a.rodada), externo(a.pit), a.revisao),
            ensure_ascii=False,
            indent=2,
        )
    )
