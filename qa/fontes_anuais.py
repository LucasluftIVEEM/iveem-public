"""Coleta em área temporária externa. Nenhum arquivo bruto vai ao site."""

import csv
import io
import zipfile
import datetime as dt
import ftplib
import hashlib
import json
import math
import re
import shutil
import statistics
import subprocess
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from lxml import html

from ciencia.reconstruir import EXP, SOF, cities, standard, vaf
from verificar_comex import CODES, fetch
from verificar_siconfi import pair, read

VAF = "https://www.sefanet.pr.gov.br/FPM_DFC/Internet/frmConsultaIndFPM"
RAIS = "ftp.mtps.gov.br"
DIVISOES = set(range(1, 100)) - {4, 34, 40, 44, 48, 54, 57, 67, 76, 83, 89, 98}
NOMES = cities()
COD6 = {c[:6]: c for c in CODES}
assert sorted(NOMES.values()) == CODES and len(COD6) == 399


def validar(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=55) as r:
        return r.read()


def bcb(folder, year):
    p = folder / "bcb.json"
    if not p.exists():
        raw = get(
            f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial=01%2F01%2F{year}&dataFinal=31%2F12%2F{year}"
        )
        p.write_bytes(raw)
    rows = json.loads(p.read_bytes())
    dates = [dt.datetime.strptime(r["data"], "%d/%m/%Y").date() for r in rows]
    rates = [float(r["valor"]) for r in rows]
    validar(
        230 < len(rows) == len(set(dates)) < 265
        and all(d.year == year for d in dates)
        and {d.month for d in dates} == set(range(1, 13))
        and min(dates).day <= 6
        and max(dates).day >= 26
        and all(math.isfinite(r) and r > 0 for r in rates),
        "calendário ou taxa SGS 1",
    )
    return statistics.mean(rates), dict(cotacoes=len(rows), sha256=sha(p))


def comex(folder, year):
    cache = folder / "mdic"
    cache.mkdir(exist_ok=True)
    (state,) = [int(r["id"]) for r in fetch(cache, "state")[0] if r["text"] == "Paraná"]
    codes = {
        r["text"]: str(r["id"])
        for r in fetch(cache, "city")[0]
        if r["text"].endswith(" - PR")
    }
    validar(sorted(codes.values()) == CODES, "Códigos MDIC")

    def consultar(month):
        body = {
            "flow": "export",
            "monthDetail": month,
            "period": {"from": f"{year}-01", "to": f"{year}-12"},
            "filters": [{"filter": "state", "values": [state]}],
            "details": [] if month else ["city"],
            "metrics": ["metricFOB", "metricKG"],
        }
        rows = fetch(cache, "mes" if month else str(year), body)["list"]
        result = {}
        for row in rows:
            key = int(row["monthNumber"]) if month else codes[row["noMunMinsgUf"]]
            vals = [str(row[k]) for k in body["metrics"]]
            validar(
                int(row["year"]) == year
                and key not in result
                and all(s.isdecimal() for s in vals),
                "linha MDIC",
            )
            result[key] = tuple(map(int, vals))
        return result

    annual, monthly = consultar(False), consultar(True)
    validar(
        set(monthly) == set(range(1, 13)) and 0 < len(annual) <= 399, "cobertura MDIC"
    )
    for k in (0, 1):
        validar(
            sum(v[k] for v in annual.values())
            == sum(v[k] for v in monthly.values())
            > 0,
            "total mensal MDIC",
        )
    # O recorte é estadual e os dois totais foram conciliados antes do preenchimento.
    lines = "".join(
        f"{c};{annual.get(c,(0,0))[0]};{annual.get(c,(0,0))[1]}\n" for c in CODES
    )
    return {c: annual.get(c, (0, 0))[0] for c in CODES}, dict(
        municipios=399,
        com_registro=len(annual),
        meses=12,
        sha256=hashlib.sha256(lines.encode()).hexdigest(),
    )


def assinatura_vaf(valores):
    """Hash dos valores extraídos. A data e hora de emissão só afetam o HTML bruto."""
    validar(sorted(valores) == CODES, "cobertura VAF")
    linhas = "".join(f"{codigo};{valores[codigo]}\n" for codigo in CODES)
    return hashlib.sha256(linhas.encode("ascii")).hexdigest()


def sefa(folder, year):
    path = folder / "vaf.html"
    if not path.exists():
        form = VAF + "1.asp"
        doc = html.fromstring(get(form))
        base = int(doc.xpath('//input[@name="eAnoBase"]/@value')[0])
        validar(year <= base, "exercício fora do formulário SEFA")
        for tp in (3, 2):
            fields = dict(
                eExercicio=year,
                eAnoindice=year + 1,
                eAnovig=year + 2,
                eAnoBase=base,
                etpIndice=tp,
                selmunicd=0,
                eIndice="",
                eMunicipio="",
                etpRelatorio=0,
                b1="Continuar",
            )
            raw = get(
                VAF + "11.asp",
                urllib.parse.urlencode(fields).encode(),
                {"Referer": form},
            )
            tx = standard(html.fromstring(raw).text_content())
            if "NAOEXISTE" in tx and tp == 3:
                continue
            path.write_bytes(raw)
            break
    raw = path.read_bytes()
    tx = standard(html.fromstring(raw).text_content())
    if "NAOEXISTEINDICEDEFINITIVO" in tx:
        return None, dict(motivo="sem_definitivo", municipios=0)
    validar("DEFINITIVO" in tx and "PROVISORIO" not in tx, "edição VAF")
    valores = vaf(raw, NOMES, year)
    return valores, dict(
        municipios=len(valores),
        sha256_valores=assinatura_vaf(valores),
        edicao="recalculo" if "RECALCULO" in tx else "definitivo",
        sha256=sha(path),
    )


def header(s):
    key = unicodedata.normalize("NFKD", s.upper()).encode("ascii", "ignore").decode()
    return re.sub("[^A-Z0-9]", "", key)


def extrair_rais(stream, *, controle=None):
    # A saída em modo texto do 7-Zip nunca é extraída para caminhos do arquivo.
    first = stream.readline()
    try:
        columns = first.decode("utf-8-sig")
    except UnicodeDecodeError:
        columns = first.decode("latin1")
    # Em 2024/25 o MTE passou a usar CSV com vírgulas e títulos "... - Código".
    # Os campos monetários também podem trazer vírgulas dentro das aspas.
    separador = "," if columns.count(",") > columns.count(";") else ";"
    cabecalho = next(csv.reader([columns], delimiter=separador, strict=True))
    keys = [header(c).removesuffix("CODIGO") for c in cabecalho]

    def index(options):
        (i,) = [i for i, k in enumerate(keys) if k in options]
        return i

    mun = index({"MUNICIPIO", "CODIGOMUNICIPIO"})
    ativo = index(
        {
            "VINCULOATIVO3112",
            "VINCULOATIVO3112IND",
            "INDVINCULOATIVO3112",
            "INDVINCULOATIVO3112IND",
        }
    )
    sub = index({"CNAE20SUBCLASSE"}) if "CNAE20SUBCLASSE" in keys else None
    classe = index({"CNAE20CLASSE"}) if "CNAE20CLASSE" in keys else None
    validar(sub is not None or classe is not None, "sem CNAE")
    # O MTE segrega os vínculos abandonados do estoque principal.
    # Não presumir que o indicador ausente significa zero.
    col_abandono = {"INDVINCULOABANDONADO", "VINCULOABANDONADO"}
    abandono = index(col_abandono) if set(keys) & col_abandono else None
    if controle is not None:
        validar(abandono is not None, "indicador de abandono ausente")
        controle.update(ativos_antes=0, abandonados=0)

    def divisao(raw, largura):
        if not raw or (raw.isdigit() and not raw.strip("0")):
            return None
        validar(
            raw.isascii() and raw.isdigit() and len(raw) in (largura - 1, largura),
            "CNAE incompleta",
        )
        d = int(raw.zfill(largura)[:2])
        validar(d in DIVISOES, "CNAE desconhecida")
        return d

    jobs = {c: Counter() for c in CODES}
    # O corpo só exige leitura de códigos ASCII. Latin-1 preserva todos os bytes,
    # inclusive nas colunas textuais não utilizadas.
    linhas = (line.decode("latin-1") for line in stream)
    for cols in csv.reader(linhas, delimiter=separador, strict=True):
        if not cols:
            continue
        validar(len(cols) == len(keys), "esquema de vínculos")
        city = cols[mun].strip()
        if not city.startswith("41"):
            continue
        active = cols[ativo].strip()
        validar(active in ("0", "1"), "vínculo sem estado")
        if active == "0":
            continue
        c = COD6.get(city)
        validar(c is not None, "município desconhecido")
        if controle is not None:
            controle["ativos_antes"] += 1
        if abandono is not None:
            flag = cols[abandono].strip()
            validar(flag in ("0", "1"), "indicador de abandono inválido")
            if flag == "1":
                if controle is not None:
                    controle["abandonados"] += 1
                continue
        # A leitura de referência usa a subclasse primeiro. Não resolver conflito por omissão.
        a = divisao(cols[sub].strip(), 7) if sub is not None else None
        b = divisao(cols[classe].strip(), 5) if classe is not None else None
        validar(not a or not b or a == b, "divisões discordantes")
        d = a or b
        validar(d is not None, "sem divisão CNAE")
        jobs[c][d] += 1
    return jobs


def tabelas_mte(year, folder):
    """A publicação agregada é um controle do estoque estadual."""
    cache = folder / "rais-tabelas.xlsx"
    if cache.is_file():
        return cache.read_bytes()
    url = (
        "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/"
        f"programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-{year}"
    )
    doc = html.fromstring(get(url))
    href = next(
        a.get("href")
        for a in doc.xpath("//a[@href]")
        if "TABELAS" in standard(a.text_content())
        and ".xlsx" in a.get("href")
        and a.get("href").startswith(url + "/")
    )
    raw = get(href.removesuffix("/view"))
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        info = z.getinfo("xl/sharedStrings.xml")
        validar(info.file_size < 30_000_000, "tabela MTE")
        text = z.read(info).decode("utf-8")
        validar(str(year) in text and "EMPREGO" in text.upper(), "edição MTE")
    cache.write_bytes(raw)
    return raw


def estoque_estadual(rows, year):
    # Identificar a coluna pelo ano e a linha pela UF. A posição muda por edição.
    anos = [r for r in rows if any(header(str(v)) == "INDICADORES" for v in r)]
    validar(len(anos) == 1, "cabeçalho da Tabela 2")
    (j,) = [i for i, v in enumerate(anos[0]) if str(v).strip() == str(year)]
    (pr,) = [r[j] for r in rows if any(str(v).strip() == "Paraná" for v in r)]
    (br,) = [r[j] for r in rows if any(header(str(v)) == "ESTOQUETOTAL" for v in r)]
    validar(
        all(type(n) in (float, int) and n == int(n) for n in (pr, br)) and 0 < pr < br,
        "estoque PR",
    )
    return int(pr)


def edicao_mte(year, folder):
    import openpyxl

    raw = tabelas_mte(year, folder)
    with zipfile.ZipFile(io.BytesIO(raw)) as pacote:
        validar(
            sum(k.file_size for k in pacote.infolist()) < 100_000_000, "tabelas MTE"
        )
    book = openpyxl.load_workbook(
        io.BytesIO(raw), read_only=True, data_only=True, keep_links=False
    )
    try:
        sheet = book["TABELA 2"]
        rows = list(sheet.iter_rows(max_row=220, max_col=30, values_only=True))
        validar(
            any(str(v).strip() == f"Ano: {year}" for row in rows for v in row),
            "ano da divulgação RAIS",
        )
        return dict(
            sha256_tabelas_mte=hashlib.sha256(raw).hexdigest(),
            estoque_pr_mte=estoque_estadual(rows, year),
        )
    finally:
        book.close()


def conciliar_rais(meta, edicao):
    validar(
        type(meta.get("abandonados")) is int
        and meta["abandonados"] >= 0
        and type(meta.get("ativos_antes")) is int
        and meta["ativos_antes"] - meta["abandonados"] == meta["estoque"],
        "tratamento do abandono",
    )
    validar(
        meta["estoque"] == edicao["estoque_pr_mte"],
        "estoque estadual diverge da Tabela 2",
    )
    return {**meta, **edicao}


def trecho_mte(p, year, name, size, i):
    """Lê uma faixa do arquivo público via REST. O 7-Zip verifica o arquivo reunido."""
    inicio, fim = size * i // 3, size * (i + 1) // 3
    with ftplib.FTP(RAIS, timeout=95, encoding="latin-1") as ftp:
        ftp.login()
        ftp.cwd(f"/pdet/microdados/RAIS/{year}")
        ftp.voidcmd("TYPE I")
        validar(ftp.size(name) == size, "edição RAIS mudou")
        with p.open("r+b") as out, ftp.transfercmd(
            "RETR " + name, rest=inicio or None
        ) as canal:
            out.seek(inicio)
            while out.tell() < fim:
                chunk = canal.recv(min(262144, fim - out.tell()))
                validar(chunk, "RAIS truncada")
                out.write(chunk)
        ftp.close()


def arquivo_rais(folder, year):
    # Apenas dados públicos não identificados, Sul ou PR, canal indicado pelo MTE.
    with ftplib.FTP(RAIS, timeout=95, encoding="latin-1") as ftp:
        ftp.login()
        ftp.cwd(f"/pdet/microdados/RAIS/{year}")
        files = {Path(f).name.upper(): Path(f).name for f in ftp.nlst()}
        names = [
            "RAIS_VINC_PUB_PR.7Z",
            "RAIS_VINC_PUB_SUL.7Z",
            f"RAIS_VINC_PUB_SUL_{year}.7Z",
        ]
        name = next((files[n] for n in names if n in files), None)
        if name is None:
            return None
        p = folder / "rais.7z"
        ftp.voidcmd("TYPE I")
        size = ftp.size(name)
        validar(0 < size < 5_000_000_000, "tamanho RAIS")
    if size >= 500_000_000:
        with p.open("xb") as out:
            out.truncate(size)
        try:
            with ThreadPoolExecutor(max_workers=3) as pool:
                list(pool.map(lambda i: trecho_mte(p, year, name, size, i), range(3)))
        except ftplib.all_errors:
            p.unlink()
    if not p.exists():
        with ftplib.FTP(RAIS, timeout=95, encoding="latin-1") as ftp, p.open(
            "xb"
        ) as out:
            ftp.login()
            ftp.cwd(f"/pdet/microdados/RAIS/{year}")
            ftp.retrbinary("RETR " + name, out.write, 1024 * 256)
    validar(p.stat().st_size == size, "RAIS truncada")
    return p


def baixar_rais(folder, year):
    exe = shutil.which("7zz") or shutil.which("7z")
    validar(exe, "7-Zip ausente")
    p = arquivo_rais(folder, year)
    if p is None:
        return None, dict(motivo="sem_arquivo")
    with subprocess.Popen(
        [exe, "x", "-so", "-bd", "-y", str(p)],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
    ) as proc:
        try:
            controle = {}
            dados = extrair_rais(proc.stdout, controle=controle)
        except Exception:
            proc.kill()
            raise
        validar(proc.wait() == 0, "arquivo RAIS inválido")
    estoque = sum(sum(v.values()) for v in dados.values())
    validar(
        estoque == controle["ativos_antes"] - controle["abandonados"],
        "balanço de vínculos",
    )
    return dados, dict(sha256=sha(p), edicao="mte_ftp", estoque=estoque, **controle)


def gravar_agregados(path, year, jobs, meta):
    """Gera a mesma matriz de controle na coleta direta e na conferência offline."""
    with path.open("x", encoding="utf-8", newline="") as fp:
        w = csv.writer(fp, delimiter=";", lineterminator="\n")
        w.writerow(["ano", "codigo_ibge_7d", "divisao_cnae", "vinculos_ativos"])
        for c in CODES:
            for k, n in sorted(jobs[c].items()):
                w.writerow([year, c, k, n])
    controle = dict(
        ano=year,
        sha256=sha(path),
        sha256_fonte=meta["sha256"],
        ativos_antes=meta["ativos_antes"],
        abandonados=meta["abandonados"],
        proveniencia="MTE, edição pública de vínculos PR/Sul, FTP do PDET",
        licenca="Revisão interna. Conferir condições de uso antes de redistribuir.",
        tratamento="Ativos em 31/12 com abandono igual a zero, PR, município e divisão da CNAE 2.0. A exclusão da divisão 84 ocorre na apuração do índice.",
        municipios=len(jobs),
        linhas=sum(len(v) for v in jobs.values()),
        total=sum(sum(v.values()) for v in jobs.values()),
    )
    with path.with_suffix(".csv.json").open("x", encoding="utf-8") as fp:
        json.dump(controle, fp, ensure_ascii=False, indent=2)
        fp.write("\n")
    return controle


def rais(folder, year):
    path = folder / "rais.csv"
    if path.exists():
        jobs = {c: {} for c in CODES}
        with path.open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f, delimiter=";"):
                c, d, n = (
                    r["codigo_ibge_7d"],
                    int(r["divisao_cnae"]),
                    int(r["vinculos_ativos"]),
                )
                validar(
                    int(r["ano"]) == year
                    and d in DIVISOES
                    and d not in jobs[c]
                    and n >= 0,
                    "chave RAIS",
                )
                jobs[c][d] = n
        meta = dict(sha256=sha(path), edicao="agregados")
    else:
        jobs, meta = baixar_rais(folder, year)
        if jobs is None:
            return None, meta
        comprovante = gravar_agregados(path, year, jobs, meta)
        meta["sha256_arquivo_mte"] = meta["sha256"]
        meta["sha256"] = comprovante["sha256"]
    meta["estoque"] = sum(sum(v.values()) for v in jobs.values())
    result = {}
    for c, row in jobs.items():
        row.pop(84, None)
        n = sum(row.values())
        validar(n > 0, "sem emprego elegível")
        cp = (86 * sum(v * v for v in row.values()) - n * n) / (85 * n * n)
        bs = sum(v for k, v in row.items() if k not in SOF) / n
        ese = sum(v for k, v in row.items() if k in EXP) / n
        result[c] = (cp, bs, ese)
    return result, dict(meta, municipios=len(result))


def par(c, year, folder, kind):
    for attempt in range(3):
        try:
            rows, digest = read(folder, c, year, kind)
            if any(r.get("uf", "PR") != "PR" for r in rows):
                raise ValueError("UF")
            rc, rt = pair(rows, kind)
            if None in (rc, rt):
                return None, digest
            validar(0 <= rt <= rc and rc > 0, "contas inconsistentes")
            return [rc, rt], digest
        except (OSError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def siconfi(folder, year):
    cache = folder / "siconfi"
    cache.mkdir(exist_ok=True)

    def consultar(c):
        result = dict(ibge=c, ano=year, hashes={}, falhas=[])
        for kind in ["dca", "rreo", "rreos"]:
            if kind == "rreos" and result.get("rreo"):
                break
            try:
                result[kind], result["hashes"][kind] = par(c, year, cache, kind)
            except (ValueError, OSError, KeyError, ArithmeticError) as e:
                result["falhas"].append(kind)
        return result

    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(consultar, CODES))
    values = {}
    for r in rows:
        d, rr = r.get("dca"), r.get("rreo") or r.get("rreos")
        if d:
            values[r["ibge"]] = 1 - d[1] / d[0]
            if rr:
                r["diferenca_bruta"] = values[r["ibge"]] - (1 - rr[1] / rr[0])
    # Nunca substituir silenciosamente uma DCA por uma razão com outro perímetro.
    path = folder / "conferencia-fiscal.json"
    path.write_text(json.dumps(rows, sort_keys=True, allow_nan=False))
    meta = dict(
        municipios=len(values),
        rreo=sum(bool(r.get("rreo") or r.get("rreos")) for r in rows),
        pares=sum("diferenca_bruta" in r for r in rows),
        sem_dca_com_rreo=sum(
            not r.get("dca") and bool(r.get("rreo") or r.get("rreos")) for r in rows
        ),
        falhas=sum(bool(r["falhas"]) for r in rows),
        lacunas_dca=[r["ibge"] for r in rows if not r.get("dca")],
        lacunas_rreo=[r["ibge"] for r in rows if not (r.get("rreo") or r.get("rreos"))],
        sha256=sha(path),
    )
    if meta["falhas"]:
        meta["motivo"] = "validacao"
        return None, meta
    if len(values) < 399:
        meta["motivo"] = "cobertura"
        return None, meta
    return values, meta
