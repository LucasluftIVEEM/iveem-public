"""Segunda conta aritmética de um ensaio ou de uma candidata local. Não divulga escores."""

from collections import defaultdict
import argparse
import csv
import json
from decimal import Decimal as D, localcontext
from pathlib import Path

from ciencia.reconstruir import vaf, cities
from fontes_anuais import sha, validar
from validar_painel import ROOT


def ler(p):
    return json.loads(p.read_bytes())


def conferir(pasta, ano, *, candidata=False):
    referencia = ler(ROOT / "ciencia/01-reconstrucao.json")
    relatorio = ler(pasta / "fontes.json")
    d = pasta / str(ano)
    ficha = next(a for a in relatorio["anos"] if a["ano"] == ano)
    ajustes = {}
    sinalizadores = {}
    if candidata:
        arquivo = pasta / "candidato.json"
        validar(
            ficha["situacao"] == "revisao"
            and sha(arquivo) == relatorio["sha256_candidata"]
            and relatorio["publicacao_autorizada"] is False,
            "candidata",
        )
        registro = ficha["fontes"]["FINBRA/Siconfi"]
        validar(
            registro.get("edicao") == "conciliada"
            and sha(d / "ff.csv") == registro.get("sha256_ff", registro["sha256"]),
            "contas",
        )
        a = dict(linhas=[r for r in ler(arquivo) if r[1] == ano], sem_par_dca=[])
        teste = dict(municipios=399)
        fiscal = {}
        with (d / "ff.csv").open(encoding="utf-8-sig") as fp:
            for r in csv.DictReader(fp, delimiter=";"):
                c = r["codigo_ibge_7d"]
                validar(c not in fiscal and int(r["ano"]) == ano, "conta duplicada")
                fiscal[c] = (r["rc"], r["rt"])
                ajustes[c] = D(r["ajuste"])
                sinalizadores[c] = ["RAIS_ESOCIAL"] + {
                    "dca": [],
                    "rreo": ["FF_AJUSTADA"],
                    "tce": ["FF_RECUPERADA"],
                }[r["origem"]]
    else:
        teste = ficha["teste_parcial"]
        arquivo = d / "teste-parcial.json"
        validar(
            teste["estado"] == "ensaio_dca" and sha(arquivo) == teste["sha256"],
            "hash do ensaio",
        )
        a = ler(arquivo)
        validar(
            a["ano"] == ano
            and a["oficial"] is False
            and a["publicacao_autorizada"] is False,
            "ensaios somente",
        )
        validar(
            sha(d / "conferencia-fiscal.json")
            == ficha["fontes"]["FINBRA/Siconfi"]["sha256"],
            "digest fiscal",
        )
        fiscal = {
            r["ibge"]: r["dca"]
            for r in ler(d / "conferencia-fiscal.json")
            if r.get("dca")
        }
    for f, k in [
        ("bcb.json", "BCB"),
        ("vaf.html", "VAF"),
        ("rais.csv", "RAIS"),
    ]:
        validar(sha(d / f) == ficha["fontes"][k]["sha256"], "insumo alterado")
    freq = defaultdict(dict)
    with (d / "rais.csv").open(encoding="utf-8-sig") as fp:
        for r in csv.DictReader(fp, delimiter=";"):
            i = r["codigo_ibge_7d"]
            setor = int(r["divisao_cnae"])
            validar(int(r["ano"]) == ano and setor not in freq[i], "chave RAIS")
            if setor != 84:
                freq[i][setor] = D(r["vinculos_ativos"])
    mdic = d / "mdic"
    codigos = {
        r["text"]: str(r["id"])
        for r in ler(mdic / "city.json")["data"][0]
        if r["text"].endswith(" - PR")
    }
    export = {
        codigos[r["noMunMinsgUf"]]: D(r["metricFOB"])
        for r in ler(mdic / f"{ano}.json")["data"]["list"]
    }
    mensal = ler(mdic / "mes.json")["data"]["list"]
    validar(
        len(mensal) == 12
        and sum(export.values()) == sum(D(r["metricFOB"]) for r in mensal),
        "exportações",
    )
    va = vaf((d / "vaf.html").read_bytes(), cities(), ano)
    validar(
        len(freq) == 399 and set(freq) == set(va) == set(codigos.values()), "municípios"
    )
    taxas = [D(r["valor"]) for r in ler(d / "bcb.json")]
    limites = [[D(str(n)) for n in par] for par in referencia["extremos_ESE_IEXP"]]
    validar(
        len(fiscal) == len(a["linhas"]) == teste["municipios"]
        and set(fiscal) == {r[0] for r in a["linhas"]}
        and sorted(set(va) - set(fiscal)) == sorted(a["sem_par_dca"]),
        "grade do ensaio",
    )
    maximos = [D(0)] * 5
    with localcontext() as ctx:
        ctx.prec = 40
        cambio = sum(taxas) / len(taxas)
        for c, y, *calc, flags in a["linhas"]:
            validar(
                y == ano and flags == sinalizadores.get(c, ["RAIS_ESOCIAL"]),
                "ano e sinalizadores",
            )
            div = freq[c]
            n = sum(div.values())
            hhi = sum((valor / n) ** 2 for valor in div.values())
            cp = (hhi - D(1) / 86) / (1 - D(1) / 86)
            rc, rt = map(D, fiscal[c])
            ff = (rc - rt) / rc + ajustes.get(c, D(0))
            sof = set(range(58, 67)) | set(range(69, 75)) | {20, 21, 26, 27, 28, 29, 30}
            exp = set(range(5, 13)) | {1, 2, 3, 16, 17, 19, 20, 24, 29, 30, 52}
            bsof = 1 - sum((v for k, v in div.items() if k in sof), D(0)) / n
            ese = sum((v for k, v in div.items() if k in exp), D(0)) / n
            iexp = export.get(c, D(0)) * cambio / va[c]
            dext = (
                sum(
                    (x - lo) / (hi - lo)
                    for x, (lo, hi) in zip([ese, iexp], limites, strict=True)
                )
                / 2
            )
            valores = [cp, ff, bsof, dext, (cp + ff + bsof + dext) / 4]
            maximos = [
                max(prev, abs(real - D(str(out))))
                for prev, real, out in zip(maximos, valores, calc, strict=True)
            ]
    validar(max(maximos) < D("1e-10"), "revisar cálculo parcial")
    return dict(
        ano=ano,
        municipios=len(fiscal),
        metodo=(
            "Candidata com conciliação fiscal. Segunda conta decimal, 40 dígitos, mesmos insumos e leitor do VAF."
            if candidata
            else "Segunda conta decimal, 40 dígitos, mesmos insumos e leitor do VAF. DCA bruta sem conciliação."
        ),
        tolerancia=1e-10,
        divergencias_acima_da_tolerancia=0,
        erro_maximo=dict(
            zip(["cp", "ff", "bsof", "dext", "iveem"], map(float, maximos))
        ),
        **{("sha256_candidata" if candidata else "sha256_ensaio"): sha(arquivo)},
        publicacao_autorizada=False,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pasta", type=Path)
    cli.add_argument("ano", type=int)
    cli.add_argument("--candidata", action="store_true")
    args = cli.parse_args()
    print(
        json.dumps(
            conferir(args.pasta, args.ano, candidata=args.candidata),
            ensure_ascii=False,
            indent=2,
        )
    )
