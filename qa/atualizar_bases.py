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
from calendario_anual import hoje, andamento
from pit_anual import conferir as conferir_pit
from fontes_anuais import (
    CODES,
    edicao_mte,
    conciliar_rais,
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


def calcular(ano, insumos, flags, *, selecao=None):
    validar(insumos.keys() == FONTES.keys(), "cinco fontes necessárias")
    saida = []
    for c in CODES if selecao is None else selecao:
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
    origens = {}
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
            origens[r["origem"]] = origens.get(r["origem"], 0) + 1
            if r["origem"] != "dca":
                flags[c] = [
                    "RAIS_ESOCIAL",
                    "FF_RECUPERADA" if r["origem"] == "tce" else "FF_AJUSTADA",
                ]
    validar(len(values) == 399, "FF incompleta")
    return values, flags, dict(meta, origens=origens)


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
                comprovante = autorizado(folder, year, "rais.csv")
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
                    municipios=len(values),
                    edicao="conciliada",
                    sha256=decl["sha256"],
                    origens=decl["origens"],
                )
            else:
                values, meta = fn(folder, year)
                if name == "RAIS" and not history and meta.get("edicao") == "agregados":
                    original = comprovante.get("sha256_fonte")
                    if original is not None:
                        validar(
                            len(original) == 64
                            and all(x in "0123456789abcdef" for x in original),
                            "hash da fonte RAIS",
                        )
                        meta["sha256_arquivo_mte"] = original
                    for k in ("ativos_antes", "abandonados"):
                        meta[k] = comprovante.get(k)
                if name == "RAIS" and values is not None and not history:
                    meta = conciliar_rais(meta, edicao_mte(year, folder))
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
                info.update(edicao_mte(year, folder))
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
            treatments=(
                "RAIS desde 2024 sem vínculos abandonados. Para variações com 2023 usar o recálculo de comparação. Divisão 84 excluída."
                if name == "RAIS" and ultimo > 2023
                else "Limites da R13 fixos. FF bruta preliminar salvo conciliação documentada. Ver inventário por fonte."
            ),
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


def testar_parcial(folder, ano, fontes, meta):
    """Teste isolado por município com DCA bruta. Nunca entra na série candidata."""
    fiscal = meta.get("FINBRA/Siconfi", {})
    if (
        set(fontes) - {"FINBRA/Siconfi"} != set(FONTES) - {"FINBRA/Siconfi"}
        or not (
            fiscal.get("motivo") == "cobertura" or fiscal.get("estado") == "preliminar"
        )
        or fiscal.get("falhas") != 0
    ):
        return None
    path = folder / "conferencia-fiscal.json"
    validar(sha(path) == fiscal["sha256"], "conferência fiscal alterada")
    rows = json.loads(path.read_bytes())
    validar(
        sorted(r["ibge"] for r in rows if r["ano"] == ano) == CODES
        and len(rows) == len(CODES),
        "grade DCA",
    )
    ff = {}
    for r in rows:
        if r.get("dca"):
            rc, rt = r["dca"]
            validar(
                type(rc) is int and type(rt) is int and rc > 0 and 0 <= rt <= rc,
                "par DCA",
            )
            ff[r["ibge"]] = 1 - rt / rc
    validar(
        len(ff) == fiscal["municipios"]
        and sorted(set(CODES) - set(ff)) == sorted(fiscal["lacunas_dca"]),
        "lacunas DCA",
    )
    if "FINBRA/Siconfi" in fontes:
        validar(ff == fontes["FINBRA/Siconfi"] and len(ff) == 399, "razões DCA")
    if not ff:
        return None
    entradas = dict(fontes)
    entradas["FINBRA/Siconfi"] = ff
    try:
        linhas = calcular(ano, entradas, {}, selecao=sorted(ff))
    except ValueError as exc:
        if str(exc) == "reestimar_limites":
            return dict(estado="limites", municipios=0, publicacao_autorizada=False)
        raise
    out = folder / "teste-parcial.json"
    salvar(
        out,
        dict(
            ano=ano,
            oficial=False,
            publicacao_autorizada=False,
            metodo="Ensaio com a DCA bruta, sem conciliação R13. Não incorporar ao painel.",
            referencia=VERSION,
            sem_par_dca=fiscal["lacunas_dca"],
            linhas=linhas,
        ),
    )
    return dict(
        estado="ensaio_dca",
        municipios=len(linhas),
        sha256=sha(out),
        publicacao_autorizada=False,
    )


def executar(
    destino, ate, cache=None, history=None, *, monitorar=False, revisadas=False
):
    data_local = hoje()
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
        primeiro <= ate < data_local.year and (not history or ate == ULTIMO),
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
        aplicar = (
            revisadas
            and not history
            and year in (2024, 2025)
            and not (folder / "ff.csv").exists()
        )
        if (monitorar or aplicar) and not history:
            pares, controle = {}, {}
            lacunas = status.get("FINBRA/Siconfi", {}).get("lacunas_dca", [])
            if 0 < len(lacunas) <= 40:
                # A disponibilidade isolada não autoriza nenhuma decisão.
                try:
                    pares, controle = conferir_pit(folder / "pit", year, lacunas)
                    salvar(folder / "conferencia-pit.json", controle)
                    rec["pit"] = dict(
                        solicitados=len(lacunas),
                        conferidos=controle["conferidos"],
                        substituicao_automatica=False,
                        sha256=sha(folder / "conferencia-pit.json"),
                    )
                except Exception:
                    rec["pit"] = dict(
                        solicitados=len(lacunas),
                        conferidos=0,
                        substituicao_automatica=False,
                    )
            if aplicar:
                from reaplicar_fiscal import reaplicar

                chave = "FINBRA/Siconfi"
                fiscal = status[chave]
                try:
                    valores, flags, metodo = reaplicar(
                        folder, year, fiscal, pares, controle
                    )
                except (
                    OSError,
                    ValueError,
                    KeyError,
                    ArithmeticError,
                    TypeError,
                    StopIteration,
                ):
                    # Uma revisão ou falha da fonte suspende as decisões antigas.
                    real.pop(chave, None)
                    fiscal.update(
                        estado="pendente", motivo="validacao", conciliacao="rever"
                    )
                else:
                    real[chave] = valores
                    status[chave] = metodo
                print(
                    year,
                    "Conciliação fiscal",
                    status[chave]["estado"],
                    status[chave].get("origens", {}),
                    flush=True,
                )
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
        # Cada ano pode ser estudado em separado. A candidata continua sem saltos.
        if not history and rec["situacao"] in {"incompleto", "intervalo"}:
            parcial = testar_parcial(folder, year, real, status)
            if parcial:
                rec["teste_parcial"] = parcial
        records.append(rec)
    resultado = dict(
        referencia=VERSION,
        ultimo_oficial=ULTIMO,
        anos=records,
        publicacao_autorizada=False,
        verificado_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    )
    if monitorar and not history:
        resultado["em_curso"] = andamento(destino / "em-curso", data_local)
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
        if not history:
            resultado["sha256_candidata"] = sha(destino / "candidato.json")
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
    cli.add_argument(
        "--monitorar",
        action="store_true",
        help="Conferir também o PIT e a cobertura do ano corrente",
    )
    cli.add_argument(
        "--revisadas",
        action="store_true",
        help="Reproduzir apenas as decisões de 2024 e 2025 com hashes confirmados",
    )
    cli.add_argument("--repetir-2023", type=Path, metavar="TABELA_R13")
    a = cli.parse_args()
    ate = a.ate or (ULTIMO if a.repetir_2023 else hoje().year - 1)
    r = executar(
        a.destino,
        ate,
        a.insumos,
        a.repetir_2023,
        monitorar=a.monitorar,
        revisadas=a.revisadas,
    )
    # A coleta automática e a retenção privada só prosseguem após a segunda conta.
    for registro in r["anos"]:
        conciliada = (
            registro["situacao"] == "revisao"
            and registro["fontes"]["FINBRA/Siconfi"].get("edicao") == "conciliada"
        )
        if (
            conciliada
            or registro.get("teste_parcial", {}).get("estado") == "ensaio_dca"
        ):
            from conferir_parcial import conferir

            ano = registro["ano"]
            controle = conferir(a.destino, ano, candidata=conciliada)
            salvar(a.destino / str(ano) / "conferencia-decimal.json", controle)
            print(
                ano,
                "verificação decimal",
                controle["municipios"],
                "municípios, erro máximo",
                max(controle["erro_maximo"].values()),
            )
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
                if "teste_parcial" in row:
                    print(
                        f"  - Ensaio interno com DCA bruta em {row['teste_parcial']['municipios']}/399 municípios.",
                        file=f,
                    )
            if "em_curso" in r:
                print(
                    f"\n{r['em_curso']['ano']} em curso. Primeira tentativa em {r['em_curso']['primeira_tentativa']}.",
                    file=f,
                )
            print(
                "\nSomente o relatório agregado é público. Edições novas exigem revisão dos insumos e da conciliação fiscal.",
                file=f,
            )
