"""Reproduz decisões documentadas apenas na mesma edição do Siconfi e do PIT."""

from decimal import Decimal as D
import csv
import json
from fontes_anuais import CODES, sha, validar
from validar_painel import ROOT

AUDITORIA = ROOT / "verificacao/conciliacao"


def validar_fontes(fiscal, comparacao, controle, linhas):
    validar(
        fiscal["sha256"] == comparacao["sha256_conferencia"] and not fiscal["falhas"],
        "Siconfi alterado",
    )
    validar(sorted(r["ibge"] for r in linhas) == CODES, "grade fiscal")
    faltam = sorted(r["ibge"] for r in linhas if not r.get("dca"))
    validar(
        faltam == sorted(fiscal["lacunas_dca"]) == sorted(controle["sha256_zip"]),
        "cobertura PIT",
    )
    validar(
        all(comparacao["sha256_zip"][c] == controle["sha256_zip"][c] for c in faltam),
        "PIT alterado",
    )


def reaplicar(folder, ano, meta, pares, controle):
    # Importação local para separar os testes de leitura da execução da coleta.
    from conciliacao_fiscal import guardar_csv
    from atualizar_bases import contas_conciliadas, salvar

    def ler(p):
        return json.loads(p.read_bytes())

    compara = next(
        x
        for x in ler(ROOT / "verificacao/confronto-pit.json")["anos"]
        if x["ano"] == ano
    )
    rel = ler(AUDITORIA / "fiscal.json")
    validada = next(x for x in rel["anos"] if x["ano"] == ano)
    decisoes = AUDITORIA / "decisoes.csv"
    f = folder / "conferencia-fiscal.json"
    validar(
        sha(f) == meta["sha256"] and sha(decisoes) == rel["sha256_decisoes"],
        "relatório alterado",
    )
    linhas = ler(f)
    validar_fontes(meta, compara, controle, linhas)
    with decisoes.open(encoding="utf-8-sig") as arq:
        referencia = [
            r for r in csv.DictReader(arq, delimiter=";") if int(r["ano"]) == ano
        ]
    validar([r["codigo_ibge"] for r in referencia] == CODES, "decisões municipais")
    dados = {r["ibge"]: r for r in linhas}
    folha = []
    for d in referencia:
        c = d["codigo_ibge"]
        r = dados[c]
        ac = d["decisao"]
        src = d["origem"]
        ajuste = D(d["ajuste_rreo"] or 0)
        validar(
            ac.split("_")[0] == src and (not ajuste or src == "rreo"),
            "origem do ajuste",
        )
        if src == "tce":
            validar(
                not (r.get("dca") or r.get("rreo") or r.get("rreos")),
                "não sobrescrever",
            )
            rc, rt = pares[c]
            evidencia = controle["sha256_zip"][c]
        else:
            validar(src in ("dca", "rreo"), "origem fiscal")
            k = "rreos" if src == "rreo" and not r.get("rreo") else src
            rc, rt = r[k]
            evidencia = r["hashes"][k]
        folha.append(
            dict(
                codigo_ibge_7d=c,
                ano=ano,
                rc=D(rc) / 100,
                rt=D(rt) / 100,
                ajuste=ajuste,
                ff=1 - D(rt) / D(rc) + ajuste,
                origem=src,
                evidencia=ac + "|" + evidencia,
            )
        )
    path = folder / "ff.csv"
    guardar_csv(path, folha)
    validar(sha(path) == validada["sha256_ff"], "decisões não reproduzidas")
    salvar(
        folder / "ff.csv.json",
        dict(
            ano=ano,
            sha256=sha(path),
            proveniencia="Siconfi e PIT, edição de 29/12/2026",
            licenca="Revisão interna",
            tratamento=rel["metodo"],
        ),
    )
    valores, flags, doc = contas_conciliadas(folder, ano)
    validar(doc["origens"] == validada["origens"], "totais por origem")
    return (
        valores,
        flags,
        dict(
            **{k: v for k, v in meta.items() if k not in ("estado", "motivo")},
            estado="conferida",
            edicao="conciliada",
            origens=doc["origens"],
            conciliados=len(valores),
            sha256_ff=doc["sha256"],
            sha256_decisoes=rel["sha256_decisoes"]
        ),
    )
