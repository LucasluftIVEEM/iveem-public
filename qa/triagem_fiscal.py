"""Sinaliza mudanças de perímetro para exame, sem selecionar nova fonte nem alterar a FF."""

import argparse
import csv
from collections import defaultdict
from decimal import Decimal
import json
from pathlib import Path
from statistics import median

from fontes_anuais import CODES, sha, validar
from validar_painel import ROOT, catalog


def diferenca(dca, rreo):
    rc, rt = map(Decimal, dca)
    rcr, rtr = map(Decimal, rreo)
    validar(0 <= rt <= rc and 0 <= rtr <= rcr and rc > 0 and rcr > 0, "par inválido")
    return rtr / rcr - rt / rc


def triagem(base, tabela, saida=None):
    esperado = json.loads((ROOT / "ciencia/01-reconstrucao.json").read_bytes())[
        "sha256_tau"
    ]
    validar(sha(tabela) == esperado, "edição da tabela fiscal")
    hist = defaultdict(list)
    with tabela.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            dados = [
                r[k] for k in ("rc_dca_bruta", "rt_dca_bruta", "rc_rreo", "rt_rreo")
            ]
            if all(dados) and Decimal(dados[0]) > 0 and Decimal(dados[2]) > 0:
                hist[r["codigo_ibge_7d"]].append(diferenca(dados[:2], dados[2:]))
    anos, revisao = [], []
    nomes = catalog()
    for info in json.loads((base / "fontes.json").read_bytes())["anos"]:
        ano = info["ano"]
        p = base / str(ano) / "conferencia-fiscal.json"
        validar(
            sha(p) == info["fontes"]["FINBRA/Siconfi"]["sha256"], "conferência fiscal"
        )
        linhas = json.loads(p.read_bytes())
        validar(
            len(linhas) == 399
            and sorted(r["ibge"] for r in linhas if r["ano"] == ano) == CODES,
            "grade anual",
        )
        brutas = []
        residuos = []
        for r in linhas:
            dca, rr = r.get("dca"), r.get("rreo") or r.get("rreos")
            revisao.append(
                [
                    ano,
                    r["ibge"],
                    nomes[r["ibge"]],
                    "sim" if dca else "não",
                    "sim" if rr else "não",
                    len(hist[r["ibge"]]),
                    "",
                    "",
                    "sem par comum",
                ]
            )
            if not (dca and rr):
                continue
            d = diferenca(dca, rr)
            brutas.append(abs(d))
            revisao[-1][-3] = str(d)
            revisao[-1][-1] = "sem referência suficiente"
            amostra = hist[r["ibge"]]
            if len(amostra) >= 3:
                residuos.append(abs(d - median(amostra)))
                revisao[-1][-2] = str(d - median(amostra))
                revisao[-1][-1] = (
                    "revisar" if residuos[-1] > Decimal("0.02") else "dentro da faixa"
                )
        anos.append(
            dict(
                ano=ano,
                comparacoes=len(brutas),
                sem_comparacao=399 - len(brutas),
                com_mediana=len(residuos),
                sem_mediana=len(brutas) - len(residuos),
                diferenca_simples_acima_002=sum(x > Decimal("0.02") for x in brutas),
                excesso_acima_002=sum(x > Decimal("0.02") for x in residuos),
                sha256_fiscal=sha(p),
            )
        )
    if saida:
        validar(
            ROOT not in saida.resolve().parents,
            "planilha de revisão fora do repositório",
        )
        with saida.open("x", encoding="utf-8-sig", newline="") as f:
            out = csv.writer(f, delimiter=";", lineterminator="\n")
            out.writerow(
                [
                    "ano",
                    "codigo_ibge",
                    "municipio",
                    "dca",
                    "rreo",
                    "anos_base_2015_2023",
                    "ff_dca_menos_ff_rreo",
                    "diferenca_menos_mediana",
                    "triagem_interna",
                ]
            )
            out.writerows(revisao)
    return dict(
        anos=anos,
        sha256_referencia=esperado,
        tratamento="Triagem prospectiva entre DCA e RREO. Referência fixa de 2015 a 2023 com pelo menos três pares. Diferença em valor absoluto acima de 0,02 após descontar a mediana municipal das diferenças assinadas. Sem substituições, desempate ou ajuste de FF.",
        publicacao_de_escores=False,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", type=Path)
    parser.add_argument("tabela", type=Path)
    parser.add_argument("--revisao", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            triagem(args.pasta, args.tabela, args.revisao), ensure_ascii=False, indent=2
        )
    )
