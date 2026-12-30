"""Conciliação prospectiva de 2024 e 2025. Somente a trilha sem valores vai ao portal."""

import argparse
import csv
import io
import json
import re
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import median
from lxml import etree

from atualizar_bases import REF, externo, salvar
from fontes_anuais import CODES, sha, validar
from pit_anual import par_pit
from validar_painel import ROOT, catalog
from verificar_siconfi import read, pair

TAU = D("0.02")
YEARS = (2024, 2025)
BASE = range(2015, 2024)
NOMES = catalog()
DED = (
    "Deduções - FUNDEB",
    "Deduções - Transferências Constitucionais",
    "Outras Deduções da Receita",
)
QUADROS = (
    "vlRealizadoAteOBimestre",
    "vlRealizadoAteOTrimestre",
    "vlRealizadoAteOQuadrimestre",
    "vlRealizadoAteSemestre",
)
BR = "Receitas Brutas Realizadas"


def ler(p):
    return json.loads(p.read_bytes())


def centavos(v):
    n = D(v) * 100
    validar(n.is_finite() and n == int(n), "centavos")
    return int(n)


def ff(par):
    if par is None:
        return None
    rc, rt = par
    validar(rc > 0 and 0 <= rt <= rc, "par contábil")
    return 1 - D(rt) / D(rc)


def med(v, n=1):
    v = [x for x in v if x is not None]
    return median(v) if len(v) >= n else None


def conferir_meses(registros, dezembro):
    for k, esperado in zip((5020, 5030), dezembro, strict=True):
        rows = sorted(
            [r for r in registros if int(r.get("idSumarioItem")) == k],
            key=lambda r: int(r.get("nrMes")),
        )
        validar(
            [int(r.get("nrMes")) for r in rows] == list(range(1, 13)),
            "grade mensal PIT",
        )
        soma = 0
        for r in rows:
            soma += centavos(r.get("vlRealizadoDoMes"))
            validar(soma == centavos(r.get("vlRealizadoAteOMes")), "acumulação PIT")
        validar(
            soma == esperado
            and all(centavos(rows[-1].get(q)) == soma for q in QUADROS),
            "fechamento PIT",
        )


def pit(pasta, c, y, digest):
    p = pasta / f"{y}_{c[:6]}_Receita.zip"
    validar(sha(p) == digest, "captura PIT diferente")
    raw = p.read_bytes()
    par = par_pit(raw, y, c)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        registros = etree.fromstring(
            z.read(f"{y}_{c[:6]}_ReceitasConsolidado.xml"),
            etree.XMLParser(resolve_entities=False, no_network=True),
        )
    validar(len({r.get("idpessoa") for r in registros}) == 1, "entidade PIT")
    conferir_meses(registros, par)
    return par


def rubricas(rows, par):
    # As deduções ausentes só contribuem com zero no teste de perímetro da R13.
    # Uma conta-pai ausente jamais fornece o numerador ou o denominador.
    v = {}
    for r in rows:
        cod = r["cod_conta"]
        if not cod.startswith("RO1."):
            continue
        k = cod, r["coluna"]
        n = centavos(r["valor"])
        validar(k not in v or v[k] == n, "rubrica ambígua")
        v[k] = n
    if par is None:
        validar(
            not any(
                re.fullmatch(r"RO1\.1\.[1-9]\.0\.00\.0\.0", k)
                for k, col in v
                if col == BR
            ),
            "examinar reconstrução",
        )
        return {}
    for pai, expr, ref in zip(
        ("RO1.0.0.0.00.0.0", "RO1.1.0.0.00.0.0"),
        (r"RO1\.[1-9]\.0\.0\.00\.0\.0", r"RO1\.1\.[1-9]\.0\.00\.0\.0"),
        par,
        strict=True,
    ):
        filhos = [v[k, col] for k, col in v if col == BR and re.fullmatch(expr, k)]
        validar(filhos and sum(filhos) == ref == v[pai, BR], "identidade DCA")
    d = [[v.get((f"RO1.{i}.0.0.00.0.0", col), 0) for col in DED] for i in (0, 1)]
    return dict(
        rc_fundeb=d[0][0],
        rc_transferencias=d[0][1],
        rc_outras=d[0][2],
        rt_fundeb=d[1][0],
        rt_transferencias=d[1][1],
        rt_outras=d[1][2],
        ff_liquida_fundeb=ff([par[0] - d[0][0], par[1]]),
        ff_liquida_total=(
            ff([par[0] - sum(d[0]), par[1] - sum(d[1])]) if par[0] > sum(d[0]) else None
        ),
    )


def fonte(pasta, c, y, r):
    validar(r["ano"] == y and not r["falhas"], "pendência técnica")
    validar(
        set(r["hashes"])
        == ({"dca", "rreo"} if r.get("rreo") else {"dca", "rreo", "rreos"}),
        "modalidades",
    )
    valores = {}
    for modalidade, h in r["hashes"].items():
        p = pasta / f"{modalidade}-{c}-{y}.json"
        validar(p.is_file() and sha(p) == h, "captura Siconfi diferente")
        rows, _ = read(pasta, c, y, modalidade)
        dca = modalidade == "dca"
        validar(
            all(
                x["uf"] == "PR"
                and (
                    x["anexo"] == "DCA-Anexo I-C"
                    if dca
                    else x["anexo"] == "RREO-Anexo 01" and int(x["periodo"]) == 6
                )
                for x in rows
            ),
            "corte do Tesouro",
        )
        a = pair(rows, modalidade)
        valores[modalidade] = a if None not in a else None
        validar(r.get(modalidade) == valores[modalidade], "par do Tesouro divergente")
        if dca:
            detalhe = rubricas(rows, valores[modalidade])
            detalhe.update(
                linhas_dca=len(rows),
                rc_incompleta_centavos=a[0] if a[1] is None else None,
            )
    return valores["dca"], valores["rreo"] or valores.get("rreos"), detalhe


def historico(p):
    validar(sha(p) == REF["sha256_tau"], "edição fiscal R13")
    delta, prev, escala = {}, {}, {}
    with p.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            k = (r["codigo_ibge_7d"], int(r["ano"]))
            validar(
                k not in prev and r["versao_regra"] == "R13-v2" and D(r["tau"]) == TAU,
                "referência",
            )
            prev[k] = D(r["ff_painel"]) if r["ff_painel"] else None
            a, b = [
                [D(r[key]) if r[key] else None for key in ks]
                for ks in [("rc_dca_bruta", "rt_dca_bruta"), ("rc_rreo", "rt_rreo")]
            ]
            escala[k] = [n * 100 if n is not None else None for n in b]
            if None not in a + b:
                delta[k] = ff(a) - ff(b)
                validar(
                    abs(delta[k] - D(r["d_bruta"])) < D("1e-10"), "diferença histórica"
                )
    validar(set(prev) == {(c, y) for c in CODES for y in BASE}, "grade histórica")
    return delta, prev, escala


def decidir(a, b, tce, h, ref, escala, tau=TAU):
    if b is None:
        if a is not None:
            return "dca_sem_rreo", ff(a)
        validar(tce is not None, "sem fonte documental")
        return "tce", ff(tce)
    validar(h is not None, "mediana ausente")
    estimativa = ff(b) + h
    rc, rt = escala
    plausivel = (
        rc is not None
        and rt is not None
        and D(".5") <= rc <= 2
        and D(1) / 3 <= rt <= 3
        and 0 <= estimativa <= 1
    )
    if a is None:
        validar(plausivel and ref is not None, "preenchimento sem base")
        return "rreo_lacuna", estimativa
    if abs(ff(a) - estimativa) <= tau:
        return "dca_confirmada", ff(a)
    if plausivel and ref is not None and abs(estimativa - ref) < abs(ff(a) - ref):
        return "rreo_conflito", estimativa
    return "dca_conflito", ff(a)


def referencias(c, y, delta, prev, escala, anos_base, vizinhos):
    difs = [delta[c, t] for t in anos_base if (c, t) in delta]
    h = med(difs, 3)
    ref = med([prev.get((c, t)) for t in vizinhos], 2)
    razoes = []
    for j in [0, 1]:
        div = med([escala.get((c, t), (None, None))[j] for t in vizinhos])
        numer = escala[c, y][j]
        razoes.append(D(numer) / D(div) if div and numer is not None else None)
    return h, ref, razoes, len(difs)


def carregar(pasta, arquivo_pit):
    controles = ler(ROOT / "verificacao/confronto-pit.json")["anos"]
    dados = {}
    for y in YEARS:
        info = next(x for x in controles if x["ano"] == y)
        p = pasta / str(y)
        f = p / "conferencia-fiscal.json"
        validar(
            sha(f) == info["sha256_conferencia"], "edição Tesouro diferente da auditada"
        )
        rows = ler(f)
        validar(sorted(r["ibge"] for r in rows) == CODES, "grade fiscal")
        for r in rows:
            c = r["ibge"]
            a, b, d = fonte(p / "siconfi", c, y, r)
            h = info["sha256_zip"][c]
            tce = pit(arquivo_pit, c, y, h)
            dados[c, y] = (
                a,
                b,
                tce,
                d,
                dict(
                    sha256_pit=h,
                    sha256_dca=r["hashes"]["dca"],
                    sha256_rreo=r["hashes"]["rreo"],
                    sha256_simplificado=r["hashes"].get("rreos"),
                    modalidade=(
                        "RREO" if r.get("rreo") else "RREO Simplificado" if b else ""
                    ),
                ),
            )
    return dados


def guardar_csv(p, rows):
    with p.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for r in rows for k in r)),
            delimiter=";",
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(rows)


def analisar(dados, tabela, out):
    out = externo(out)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    delta, prev, escala = historico(tabela)
    for (c, y), (a, b, tce, *_) in dados.items():
        prev[c, y] = ff(a or b or tce)
        escala[c, y] = b or [None, None]
        if a and b:
            delta[c, y] = ff(a) - ff(b)
    rel = dict(
        anos=[],
        referencia=sha(tabela),
        metodo="Extensão prospectiva da R13-v2. Mediana municipal fixa de 2015 a 2023 e dois anos anteriores para escala e trajetória. Sem arredondamento intermediário para a decisão.",
        publicacao_de_escores=False,
    )
    priv, pub = [], []
    finais = {}
    for y in YEARS:
        pasta = out / str(y)
        pasta.mkdir()
        decisao, origem = Counter(), Counter()
        cenarios = defaultdict(list)
        folha = []
        for c in CODES:
            a, b, tce, extra, hashes = dados[c, y]
            h, ref, razoes, n = referencias(
                c, y, delta, prev, escala, BASE, (y - 2, y - 1)
            )
            ac, final = decidir(a, b, tce, h, ref, razoes)
            validar(D(".5") <= final < 1, "rever nível de FF")
            finais[c, y] = final
            decisao[ac] += 1
            src = ac.split("_")[0]
            origem[src] += 1
            rc, rt = {"dca": a, "rreo": b, "tce": tce}[src]
            ajuste = h if src == "rreo" else D(0)
            pubrow = dict(
                ano=y,
                codigo_ibge=c,
                municipio=NOMES[c],
                dca=int(bool(a)),
                rreo=int(bool(b)),
                pit=1,
                decisao=ac,
                origem=src,
                ajuste_rreo=ajuste if src == "rreo" else None,
                liquida_nao_calculavel=int(
                    bool(a) and extra["ff_liquida_total"] is None
                ),
            )
            for tau in ("0.01", "0.02", "0.03", "0.04", "0.05"):
                _, v = decidir(a, b, tce, h, ref, razoes, D(tau))
                cenarios["tau_" + tau].append(abs(v - final))
            for key, anos, viz in [
                (
                    "janela_disponivel",
                    BASE,
                    [t for t in range(y - 2, y + 3) if t != y and t <= 2025],
                ),
                ("mediana_expansiva", range(2015, y), (y - 2, y - 1)),
            ]:
                h2, ref2, s2, _ = referencias(c, y, delta, prev, escala, anos, viz)
                _, v = decidir(a, b, tce, h2, ref2, s2)
                cenarios[key].append(abs(v - final))
            pubrow["sensivel_limiar"] = int(
                any(
                    v[-1] > D("1e-10")
                    for k, v in cenarios.items()
                    if k.startswith("tau_")
                )
            )
            pubrow["sensivel_janela"] = int(
                cenarios["janela_disponivel"][-1] > D("1e-10")
            )
            pub.append(pubrow)
            par = ff(b) + h if b else None
            if a and b:
                validar(
                    (abs(ff(a) - par) > TAU) == ac.endswith("conflito"),
                    "classificação do conflito",
                )
            linha = dict(
                codigo_ibge_7d=c,
                ano=y,
                rc=D(rc) / 100,
                rt=D(rt) / 100,
                ajuste=ajuste,
                ff=final,
                origem=src,
                evidencia=ac
                + "|"
                + (
                    hashes["sha256_pit"]
                    if src == "tce"
                    else (
                        hashes["sha256_simplificado"] or hashes["sha256_rreo"]
                        if src == "rreo"
                        else hashes["sha256_dca"]
                    )
                ),
            )
            folha.append(linha)
            priv.append(
                dict(
                    **pubrow,
                    rc_dca_centavos=a[0] if a else None,
                    rt_dca_centavos=a[1] if a else None,
                    rc_rreo_centavos=b[0] if b else None,
                    rt_rreo_centavos=b[1] if b else None,
                    rc_pit_centavos=tce[0],
                    rt_pit_centavos=tce[1],
                    ff_dca=ff(a),
                    ff_rreo=ff(b),
                    ff_pit=ff(tce),
                    n_historico=n,
                    mediana=h,
                    referencia=ref,
                    escala_rc=razoes[0],
                    escala_rt=razoes[1],
                    rreo_equivalente=par,
                    excesso=ff(a) - par if a and b else None,
                    ajuste=ajuste,
                    ff_final=final,
                    **extra,
                    **hashes,
                )
            )
        controle = {
            k: dict(mudancas=sum(d > D("1e-10") for d in v), maxima_ff=float(max(v)))
            for k, v in sorted(cenarios.items())
        }
        comparacoes = {}
        for k in ("ff_dca", "ff_rreo", "ff_pit"):
            desvios = [
                abs(r[k] - r["ff_final"])
                for r in priv
                if r["ano"] == y and r[k] is not None
            ]
            comparacoes[k] = dict(
                pares=len(desvios),
                media_absoluta_ff=float(sum(desvios) / len(desvios)),
                maxima_absoluta_ff=float(max(desvios)),
                acima_de_002=sum(d > TAU for d in desvios),
            )
        path = pasta / "ff.csv"
        guardar_csv(path, folha)
        salvar(
            pasta / "ff.csv.json",
            dict(
                ano=y,
                sha256=sha(path),
                proveniencia="Tesouro Nacional, DCA I-C e RREO 01. PIT/TCE-PR para pares sem cobertura. Ver trilha por município.",
                licenca="Conferência interna. Não incorporar automaticamente.",
                tratamento=rel["metodo"],
            ),
        )
        rel["anos"].append(
            dict(
                ano=y,
                municipios=len(folha),
                origens=dict(origem),
                decisoes=dict(decisao),
                pares_dca_com_soma_conferida=sum(bool(dados[c, y][0]) for c in CODES),
                pares_pit_com_12_meses=len(CODES),
                liquida_nao_calculavel=sum(
                    r["liquida_nao_calculavel"] for r in pub if r["ano"] == y
                ),
                sensibilidade=controle,
                comparacoes_brutas=comparacoes,
                sha256_ff=sha(path),
            )
        )
    for c in CODES:
        for y in (2023, 2024):
            v = [finais.get((c, t), prev[c, t]) for t in (y - 1, y, y + 1)]
            validar(
                None in v or not all(abs(v[1] - w) >= D(".20") for w in (v[0], v[2])),
                "salto isolado",
            )
    guardar_csv(out / "revisao.csv", priv)
    guardar_csv(out / "decisoes.csv", pub)
    rel["sha256_decisoes"] = sha(out / "decisoes.csv")
    salvar(out / "fiscal.json", rel)
    return rel


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for k in ("rodada", "pit", "tabela", "saida"):
        cli.add_argument(k, type=Path)
    a = cli.parse_args()
    rel = analisar(carregar(a.rodada, a.pit), a.tabela, a.saida)
    for row in rel["anos"]:
        print(row["ano"], row["origens"], row["decisoes"])
