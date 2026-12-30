"""Reconfere os casos em que deduzir todas as rubricas inviabiliza o denominador."""

import argparse
import csv
import json
import re
from pathlib import Path
from atualizar_bases import externo, salvar
from conciliacao_fiscal import DED, centavos, rubricas
from verificar_siconfi import pair, read
from validar_painel import ROOT
from fontes_anuais import validar, sha


def verificar(origem, pasta):
    pasta = externo(pasta)
    pasta.mkdir(mode=0o700, parents=True, exist_ok=False)
    with (ROOT / "verificacao/conciliacao/decisoes.csv").open(
        encoding="utf-8-sig"
    ) as f:
        dados = [
            r
            for r in csv.DictReader(f, delimiter=";")
            if r["liquida_nao_calculavel"] == "1"
        ]
    saida = []
    for r in dados:
        y, c = int(r["ano"]), r["codigo_ibge"]
        controle = next(
            x
            for x in json.loads((ROOT / "verificacao/confronto-pit.json").read_bytes())[
                "anos"
            ]
            if x["ano"] == y
        )
        original = origem / str(y) / "conferencia-fiscal.json"
        validar(sha(original) == controle["sha256_conferencia"], "edição Siconfi")
        esperado = next(x for x in json.loads(original.read_bytes()) if x["ibge"] == c)
        modo = "rreo" if esperado.get("rreo") else "rreos"
        for k in ("dca", modo):
            rows, h = read(pasta, c, y, k)
            par = pair(rows, k)
            validar(
                h == esperado["hashes"][k] and par == esperado[k], "revisão de fonte"
            )
            validar(None not in par, "par ausente")
            if k == modo:
                rreo_hash = h
                continue
            dca_hash = h
            d = rubricas(rows, par)
            validar(
                d["ff_liquida_total"] is None and r["decisao"] == "dca_confirmada",
                "rever deduções",
            )
            valores = {
                (a["cod_conta"], a["coluna"]): centavos(a["valor"]) for a in rows
            }
            componentes = {
                cod
                for cod, col in valores
                if re.fullmatch(r"RO1\.[1-9]\.0\.0\.00\.0\.0", cod)
            }
            for col in DED:
                validar(
                    sum(valores.get((cod, col), 0) for cod in componentes)
                    == valores.get(("RO1.0.0.0.00.0.0", col), 0),
                    "grupo de deduções",
                )
            efeito = par[0] - sum(
                d[k] for k in ["rc_fundeb", "rc_transferencias", "rc_outras"]
            )
        saida.append(
            dict(
                ano=y,
                codigo_ibge=c,
                municipio=r["municipio"],
                sha256_dca=dca_hash,
                sha256_rreo=rreo_hash,
                modalidade=modo,
                sha256_conferencia_original=controle["sha256_conferencia"],
                saldo_apos_deducoes="zero" if efeito == 0 else "negativo",
                origem=r["origem"],
                razao_liquida=None,
            )
        )
    return saida


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("rodada", type=Path)
    cli.add_argument("destino", type=Path)
    a = cli.parse_args()
    rel = verificar(a.rodada, a.destino)
    salvar(a.destino / "deducoes.json", rel)
    print(
        len(rel),
        "denominadores não positivos. Os hashes da DCA e do RREO coincidem com os da rodada.",
    )
