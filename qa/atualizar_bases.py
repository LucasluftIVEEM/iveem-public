"""Atualização anual do IVEEM com retenção de resultados candidatos para revisão."""

import argparse
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from ciencia.reconstruir import fiscal
from fontes_anuais import (
    CODES,
    edicao_mte,
    bcb,
    comex,
    rais,
    sefa,
    siconfi,
    sha,
    validar,
)
from validar_painel import ROOT, VERSION, load, validate
from validar_candidata import compare

FONTES = {
    "RAIS": rais,
    "FINBRA/Siconfi": siconfi,
    "Comex Stat": comex,
    "BCB": bcb,
    "VAF": sefa,
}
ORIGEM = {
    "RAIS": "MTE, RAIS, vínculos ativos em 31/12, CNAE 2.0",
    "FINBRA/Siconfi": "Tesouro Nacional, DCA I-C e RREO 01",
    "Comex Stat": "MDIC, API de municípios e totais mensais do Paraná",
    "BCB": "SGS 1, dólar venda, média anual",
    "VAF": "SEFA-PR, IPM, ano-base, valor adicionado fiscal",
}
REF = json.loads((ROOT / "ciencia/01-reconstrucao.json").read_bytes())
LIMITES = REF["extremos_ESE_IEXP"]
ULTIMO = max(a["ano"] for a in REF["anos"])


def salvar(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def externo(path):
    p = path.resolve()
    validar(p != ROOT and ROOT not in p.parents, "escolha área de trabalho externa")
    return p


def calcular(ano, insumos, flags):
    validar(insumos.keys() == FONTES.keys(), "cinco fontes necessárias")
    saida = []
    for c in CODES:
        cp, bs, ese = insumos["RAIS"][c]
        ff = insumos["FINBRA/Siconfi"][c]
        iexp = insumos["Comex Stat"][c] * insumos["BCB"] / insumos["VAF"][c]
        parcelas = []
        for x, (lo, hi) in zip((ese, iexp), LIMITES, strict=True):
            # Sem recorte silencioso ou alteração da escala dos anos anteriores.
            validar(lo <= x <= hi, "reestimar_limites")
            parcelas.append((x - lo) / (hi - lo))
        dext = sum(parcelas) / 2
        score = (cp + ff + bs + dext) / 4
        validar(all(0 <= x <= 1 for x in [cp, ff, bs, dext, score]), "pilares")
        saida.append([c, ano, cp, ff, bs, dext, score, flags.get(c, ["RAIS_ESOCIAL"])])
    return saida


def autorizado(folder, year, name):
    p = folder / name
    meta = json.loads((folder / (name + ".json")).read_bytes())
    validar(
        meta["ano"] == year
        and meta["sha256"] == sha(p)
        and all(
            isinstance(meta[k], str) and meta[k].strip()
            for k in ("proveniencia", "licenca", "tratamento")
        ),
        "manifesto de entrada",
    )
    return meta


def contas_conciliadas(folder, year):
    meta = autorizado(folder, year, "ff.csv")
    values = {}
    flags = {}
    with (folder / "ff.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            c = r["codigo_ibge_7d"]
            validar(
                c in CODES
                and c not in values
                and int(r["ano"]) == year
                and r["evidencia"].strip(),
                "chave fiscal",
            )
            rc, rt, ajuste = float(r["rc"]), float(r["rt"]), float(r["ajuste"])
            ff = (rc - rt) / rc + ajuste
            validar(
                0 <= rt <= rc
                and rc > 0
                and 0 <= ff <= 1
                and abs(ff - float(r["ff"])) < 1e-10,
                "razão fiscal",
            )
            validar(
                r["origem"] in {"dca", "rreo", "tce"}
                and (ajuste == 0 or r["origem"] == "rreo"),
                "ajuste sem fonte",
            )
            values[c] = ff
            if r["origem"] != "dca":
                flags[c] = ["RAIS_ESOCIAL", "FF_AJUSTADA"]
    validar(len(values) == 399, "FF incompleta")
    return values, flags, meta


def preparar(folder, year, history=None):
    """A coleta continua se uma fonte faltar. Apenas metadados definidos aqui saem da área restrita."""
    real = {}
    status = {}
    flags = {}
    if history:
        expected = next(r for r in REF["anos"] if r["ano"] == year)
        mdic = json.loads((ROOT / "analises/01-comex.json").read_bytes())["anos"]
        hashes = {
            "RAIS": expected["sha256_rais"],
            "BCB": expected["sha256_bcb"],
            "VAF": expected["sha256_vaf"],
            "Comex Stat": next(r["sha256"] for r in mdic if r["ano"] == year),
            "FINBRA/Siconfi": REF["sha256_tau"],
        }
    for name, fn in FONTES.items():
        info = {}
        try:
            if name == "RAIS" and (folder / "rais.csv").exists() and not history:
                autorizado(folder, year, "rais.csv")
            if name == "FINBRA/Siconfi" and history:
                validar(sha(history) == REF["sha256_tau"], "arquivo R13")
                ff, _ = fiscal(CODES, history)
                values = {c: ff[c, year] for c in CODES}
                meta = dict(
                    municipios=len(values), edicao="historico", sha256=sha(history)
                )
            elif name == "FINBRA/Siconfi" and (folder / "ff.csv").exists():
                values, flags, decl = contas_conciliadas(folder, year)
                meta = dict(
                    municipios=len(values), edicao="conciliada", sha256=decl["sha256"]
                )
            else:
                values, meta = fn(folder, year)
            if history:
                validar(meta["sha256"] == hashes[name], "edição histórica divergente")
            if values is not None:
                if name != "BCB":
                    validar(sorted(values) == CODES, "grade incompleta")
                real[name] = values
            info = dict(
                estado="conferida" if values is not None else "pendente", **meta
            )
            if name == "FINBRA/Siconfi" and values is not None and "edicao" not in meta:
                info["estado"] = "preliminar"
        except (OSError, TimeoutError, ConnectionError):
            info = dict(estado="pendente", motivo="conexao")
        except Exception as e:
            # Não expor caminhos, respostas ou conteúdo dos arquivos na execução pública.
            info = dict(estado="pendente", motivo="validacao")
            with (folder / "erros.log").open("a") as f:
                print(name, type(e).__name__, str(e)[:300], file=f)
        if name == "RAIS" and info["estado"] == "pendente":
            try:
                info["sha256_tabelas_mte"] = edicao_mte(year)
            except Exception:
                # Relatar o insucesso da consulta secundária independentemente do FTP.
                info["tabelas_mte"] = "nao_confirmadas"
        status[name] = info
        print(year, name, info["estado"], info.get("motivo", ""), flush=True)
    return real, status, flags


def gerar(pasta, base, cidades, series, registros, ultimo):
    linhas = sorted(series, key=lambda x: (x[0], x[1]))
    path = pasta / "candidato.json"
    salvar(path, linhas)
    sources = {}
    for name in FONTES:
        p = pasta / (name.split("/")[-1] + ".json")
        salvar(
            pasta / p.name,
            [dict(ano=item["ano"], **item["fontes"][name]) for item in registros],
        )
        sources[name] = dict(
            edition=f"até {ultimo}",
            provenance=ORIGEM[name],
            licensing="Uso interno. Verificar termos de cada edição antes de redistribuir.",
            coverage="399 municípios ou média estadualmente aplicada do SGS 1",
            treatments="Limites da R13 fixos. FF bruta preliminar salvo conciliação documentada. Ver inventário por fonte.",
            sha256=sha(p),
        )
    m = dict(
        status="candidate",
        schema="compact-v1",
        reference_version=VERSION,
        version=f"revisao-{ultimo}-{sha(path)[:12]}",
        first_year=2006,
        last_year=ultimo,
        sha256=sha(path),
        sources=sources,
        historical_changes=[],
    )
    salvar(pasta / "manifesto.json", m)
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "qa/validar_candidata.py"),
            "--candidato",
            str(path),
            "--manifesto",
            str(pasta / "manifesto.json"),
            "--saida",
            str(pasta / "comparacao.json"),
        ],
        check=True,
    )
    report = compare(base, linhas, cidades, ultimo, [])
    validar(
        report["historico_alterado"] == 0 and not report["publicacao_autorizada"],
        "preservar referência",
    )
    return report


def executar(destino, ate, cache=None, history=None):
    base, cidades = load()
    validate(base, cidades)
    validar(
        REF["serie"] == VERSION and max(r[1] for r in base) == ULTIMO, "revisar período"
    )
    destino = externo(destino)
    destino.mkdir(mode=0o700, parents=True, exist_ok=False)
    if cache:
        cache = externo(cache)
        validar(
            cache.is_dir() and cache not in destino.parents, "separe insumos e destino"
        )
    primeiro = ULTIMO if history else ULTIMO + 1
    validar(
        primeiro <= ate < dt.date.today().year and (not history or ate == ULTIMO),
        "somente anos encerrados",
    )
    records = []
    series = [r for r in base if r[1] < primeiro]
    ultimo = primeiro - 1
    for year in range(primeiro, ate + 1):
        folder = destino / str(year)
        if cache and (cache / str(year)).exists():
            inp = externo(cache / str(year))
            validar(
                not any(p.is_symlink() for p in inp.rglob("*")),
                "não usar links na entrada",
            )
            shutil.copytree(inp, folder)
        else:
            folder.mkdir()
        real, status, flags = preparar(folder, year, history)
        if history:
            flags = {r[0]: r[7] for r in base if r[1] == year}
        rec = dict(ano=year, fontes=status, situacao="incompleto")
        if len(real) == len(FONTES):
            if year != ultimo + 1:
                rec["situacao"] = "intervalo"
            else:
                try:
                    novas = calcular(year, real, flags)
                except ValueError as exc:
                    if str(exc) != "reestimar_limites":
                        raise
                    rec["situacao"] = "limites"
                else:
                    series.extend(novas)
                    ultimo = year
                    rec["situacao"] = "revisao"
        records.append(rec)
    resultado = dict(
        referencia=VERSION,
        ultimo_oficial=ULTIMO,
        anos=records,
        publicacao_autorizada=False,
        verificado_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    )
    if ultimo >= primeiro:
        rep = gerar(
            destino,
            base,
            cidades,
            series,
            [r for r in records if r["ano"] <= ultimo],
            ultimo,
        )
        resultado["candidata"] = dict(
            ate=ultimo,
            novas_linhas=rep["novas_linhas"],
            historico_alterado=rep["historico_alterado"],
        )
        if history:
            resultado["retrospectiva"] = dict(
                ano=ULTIMO,
                municipios=399,
                erro_maximo=rep["maximo_absoluto"],
                tolerancia=1e-10,
            )
    if history:
        validar("retrospectiva" in resultado, "retrospectiva incompleta")
    resultado["serie_preservada"] = (
        sha(ROOT / "data/iveem.json")
        == json.loads((ROOT / "release.json").read_bytes())["sha256"]
    )
    validar(resultado["serie_preservada"], "integridade")
    salvar(destino / "fontes.json", resultado)
    return resultado


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destino", type=Path)
    cli.add_argument("--ate", type=int)
    cli.add_argument("--insumos", type=Path)
    cli.add_argument("--repetir-2023", type=Path, metavar="TABELA_R13")
    a = cli.parse_args()
    ate = a.ate or (ULTIMO if a.repetir_2023 else dt.date.today().year - 1)
    r = executar(a.destino, ate, a.insumos, a.repetir_2023)
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            print(
                "## Atualização das bases do IVEEM\n\nSérie oficial preservada. Conferência de disponibilidade e estrutura.\n",
                file=f,
            )
            for row in r["anos"]:
                print(
                    f'- **{row["ano"]}** · {row["situacao"]} · '
                    + ", ".join(
                        k + " (" + v["estado"] + ")" for k, v in row["fontes"].items()
                    ),
                    file=f,
                )
            print(
                "\nSomente o relatório agregado é público. Edições novas exigem revisão dos insumos e da conciliação fiscal.",
                file=f,
            )
