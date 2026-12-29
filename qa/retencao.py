"""Seleciona e confere somente resultados para revisão em ambiente privado."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

from validar_painel import VERSION, ROOT


def exigir(ok):
    if not ok:
        raise ValueError("Relatório ou cálculo incompatível. Não arquivar.")


def selecionar(rel):
    exigir(
        rel["referencia"] == VERSION
        and rel["ultimo_oficial"] == 2023
        and rel["serie_preservada"] is True
        and rel["publicacao_autorizada"] is False
    )
    files = {}
    anos = [r["ano"] for r in rel["anos"]]
    exigir(anos == list(range(2024, 2024 + len(anos))) and 0 < len(anos) <= 77)
    fim = 2023
    if "candidata" in rel:
        candidate = rel["candidata"]
        fim = candidate["ate"]
        exigir(
            type(fim) is int
            and fim in anos
            and candidate["novas_linhas"] == 399 * (fim - 2023)
            and candidate["historico_alterado"] == 0
            and all(r["situacao"] == "revisao" for r in rel["anos"] if r["ano"] <= fim)
        )
        files["candidato.json"] = rel["sha256_candidata"]
    for row in rel["anos"]:
        trial = row.get("teste_parcial")
        if trial and trial.get("estado") == "ensaio_dca":
            exigir(
                type(row["ano"]) is int
                and row["ano"] > fim
                and type(trial["municipios"]) is int
                and (
                    (row["situacao"] == "incompleto" and 0 < trial["municipios"] < 399)
                    or (
                        row["situacao"] == "intervalo"
                        and row["ano"] > fim + 1
                        and trial["municipios"] == 399
                    )
                )
                and trial["publicacao_autorizada"] is False
            )
            files[f"{row['ano']}/teste-parcial.json"] = trial["sha256"]
    exigir(all(re.fullmatch("[a-f0-9]{64}", v) for v in files.values()))
    return files


def guardar(publico, calculo, destino):
    for p in (publico, calculo, destino):
        exigir(ROOT not in p.resolve().parents and p.resolve() != ROOT)
    files = selecionar(json.loads(publico.read_bytes()))
    exigir(
        files
        and files == selecionar(json.loads((calculo / "fontes.json").read_bytes()))
    )
    for nome, esperado in files.items():
        exigir(hashlib.sha256((calculo / nome).read_bytes()).hexdigest() == esperado)
    nomes = list(files) + ["fontes.json"]
    if "candidato.json" in files:
        nomes += [
            "manifesto.json",
            "comparacao.json",
            "BCB.json",
            "RAIS.json",
            "Siconfi.json",
            "VAF.json",
            "Comex Stat.json",
        ]
    exigir(
        all((calculo / n).is_file() and not (calculo / n).is_symlink() for n in nomes)
    )
    destino.mkdir(mode=0o700, exist_ok=False)
    for nome in nomes:
        (destino / nome).parent.mkdir(mode=0o700, exist_ok=True)
        shutil.copyfile(calculo / nome, destino / nome)
    shutil.copyfile(publico, destino / "publico.json")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("relatorio", type=Path)
    cli.add_argument("--calculo", type=Path)
    cli.add_argument("--destino", type=Path)
    args = cli.parse_args()
    if args.calculo or args.destino:
        exigir(args.calculo and args.destino)
        guardar(args.relatorio, args.calculo, args.destino)
    else:
        r = json.loads(args.relatorio.read_bytes())
        files = selecionar(r)
        if files:
            assinatura = hashlib.sha256(
                json.dumps(files, sort_keys=True).encode()
            ).hexdigest()
            ano = max(
                [r.get("candidata", {}).get("ate", 2023)]
                + [
                    int(nome.split("/")[0])
                    for nome in files
                    if nome.endswith("/teste-parcial.json")
                ]
            )
            print(f"ano={ano}")
            print(f"nome=revisao-{ano}-{assinatura}")
