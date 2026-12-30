"""Reconsulta os casos de triagem, os arquivos do PIT e as edições de MTE e VAF."""

import argparse
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from atualizar_bases import externo
from fontes_anuais import edicao_mte, sefa, validar
from pit_anual import conferir
from validar_painel import ROOT
from verificar_siconfi import pair, read


def rever(pasta, preservada=False):
    pasta = externo(pasta)
    pasta.mkdir(mode=0o700, parents=True, exist_ok=preservada)
    arq = ROOT / "verificacao/conciliacao"
    rel = json.loads((arq / "reconsulta.json").read_bytes())
    with (arq / "decisoes.csv").open(encoding="utf-8-sig") as f:
        decisoes = list(csv.DictReader(f, delimiter=";"))
    casos = {
        (int(r["ano"]), r["codigo_ibge"])
        for r in decisoes
        if r["decisao"] != "dca_confirmada"
    }
    validar(casos == {(r["ano"], r["ibge"]) for r in rel["tesouro"]}, "triagem")
    for y in [2024, 2025]:
        (pasta / str(y)).mkdir(exist_ok=preservada)

    def tesouro(r):
        y, c, k = r["ano"], r["ibge"], r["tipo"]
        local = pasta / str(y)
        if preservada:
            validar((local / f"{k}-{c}-{y}.json").is_file(), "captura ausente")
        linhas, h = read(local, c, y, k)
        validar(
            len(linhas) == r["linhas"]
            and h == r["sha256"]
            and r["mesmo_hash"]
            and r["mesmo_par"],
            "rever Siconfi",
        )
        pair(linhas, k)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(tesouro, rel["tesouro"]))
    print(
        len(casos), "casos e", len(rel["tesouro"]), "consultas do Tesouro confirmadas."
    )
    for ref in rel["pit"]:
        y = ref["ano"]
        faltas = sorted(
            r["codigo_ibge"] for r in decisoes if int(r["ano"]) == y and r["dca"] == "0"
        )
        _, pit = conferir(pasta / "pit", y, faltas)
        validar(pit == ref, "rever PIT")
        local = pasta / str(y)
        mte = edicao_mte(y, local)
        validar(dict(ano=y, **mte) in rel["mte"], "rever MTE")
        _, vaf = sefa(local, y)
        anterior = next(r for r in rel["vaf"] if r["ano"] == y)

        def sem_hora(r):
            return {k: v for k, v in r.items() if k not in {"ano", "sha256"}}

        validar(sem_hora(vaf) == sem_hora(anterior), "rever VAF")
        print(
            y, len(faltas), "arquivos PIT, Tabela 2 do MTE e estado do VAF confirmados."
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pasta", type=Path)
    cli.add_argument(
        "--reler", action="store_true", help="Aceitar pasta de capturas preservadas"
    )
    a = cli.parse_args()
    rever(a.pasta, a.reler)
