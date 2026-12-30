"""Repete o recorte original por divisão e o estoque principal em uma única leitura."""

import argparse
from collections import Counter
import csv
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from fontes_anuais import COD6, DIVISOES, arquivo_rais, header, sha, validar


def assinatura(freq):
    # Tuplas não nulas. Inclui a administração pública antes da construção dos pilares.
    digest = hashlib.sha256()
    for (c, k), n in sorted(freq.items()):
        if n:
            digest.update(f"{c};{k};{n}\n".encode("ascii"))
    return dict(
        pares=len(freq),
        municipios=len({c for c, k in freq}),
        total=sum(freq.values()),
        sha256=digest.hexdigest(),
    )


def divisao(texto, largura):
    # O processamento arquivado usa subclasse e depois classe, com zeros à esquerda.
    digitos = re.sub(r"[^0-9]", "", texto)
    d = int(digitos.zfill(largura)[:2])
    return d or None


def resumir(fp):
    line = fp.readline()
    try:
        titulos = line.decode("utf-8-sig")
    except UnicodeDecodeError:
        titulos = line.decode("latin-1")
    sep = "," if titulos.count(",") > titulos.count(";") else ";"
    keys = [
        header(k).removesuffix("CODIGO")
        for k in next(csv.reader([titulos], delimiter=sep))
    ]

    def pos(options, obrigatorio=True):
        cols = [i for i, k in enumerate(keys) if k in options]
        validar(len(cols) == 1 or (not obrigatorio and not cols), "layout RAIS")
        return cols[0] if cols else None

    cod = pos({"MUNICIPIO", "CODIGOMUNICIPIO"})
    ativo = pos(
        {
            "VINCULOATIVO3112",
            "VINCULOATIVO3112IND",
            "INDVINCULOATIVO3112",
            "INDVINCULOATIVO3112IND",
        }
    )
    sub = pos({"CNAE20SUBCLASSE"}, False)
    cl = pos({"CNAE20CLASSE"}, False)
    ab = pos({"INDVINCULOABANDONADO", "VINCULOABANDONADO"}, False)
    validar(sub is not None or cl is not None, "sem CNAE")
    total = Counter()
    principal = Counter()
    invalidas = classe = conflito = ativos = excluidos = invalidas_principal = 0
    for r in csv.reader(
        (line.decode("latin1") for line in fp), delimiter=sep, strict=True
    ):
        if not r:
            continue
        validar(len(r) == len(keys), "linha RAIS")
        c = r[cod].strip()
        if not c.startswith("41"):
            continue
        validar(r[ativo].strip() in {"0", "1"}, "estado")
        if r[ativo].strip() != "1":
            continue
        m = COD6[c]
        ativos += 1
        flag = r[ab].strip() if ab is not None else None
        validar(flag in {None, "0", "1"}, "abandono")
        excluidos += flag == "1"
        a = divisao(r[sub], 7) if sub is not None else None
        b = divisao(r[cl], 5) if cl is not None else None
        if a and b and a != b:
            conflito += 1
        d = a or b
        if d is None:
            invalidas += 1
            invalidas_principal += flag == "0"
            continue
        if not a:
            classe += 1
        total[m, d] += 1
        if flag == "0":
            principal[m, d] += 1
    validar(ativos == sum(total.values()) + invalidas, "balanço de ativos")
    if ab is not None:
        validar(
            ativos == sum(principal.values()) + invalidas_principal + excluidos,
            "balanço filtrado",
        )
    return dict(
        ativos=ativos,
        indicador_abandono=ab is not None,
        abandonados=excluidos if ab is not None else None,
        subclasse_disponivel=sub is not None,
        classe_disponivel=cl is not None,
        via_classe=classe,
        divisoes_discordantes=conflito,
        sem_divisao=invalidas,
        fora_do_catalogo=sum(n for (_, d), n in total.items() if d not in DIVISOES),
        original=assinatura(total),
        principal=assinatura(principal) if ab is not None else None,
    )


def repetir(ano):
    validar(2022 <= ano <= 2025, "escopo")
    exe = shutil.which("7zz") or shutil.which("7z")
    validar(exe, "instale 7-Zip")
    with tempfile.TemporaryDirectory() as tmp:
        p = arquivo_rais(Path(tmp), ano)
        validar(p, "arquivo indisponível")
        with subprocess.Popen(
            [exe, "x", "-so", "-bd", "-y", str(p)],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
        ) as proc:
            try:
                rel = resumir(proc.stdout)
            except Exception:
                proc.kill()
                raise
            validar(proc.wait() == 0, "falha no arquivo")
        return dict(ano=ano, sha256_fonte=sha(p), **rel)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ano", type=int)
    r = repetir(parser.parse_args().ano)
    print(json.dumps(r, sort_keys=True))
