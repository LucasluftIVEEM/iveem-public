"""Confronto das 52 lacunas documentais A03 com as respostas públicas do Tesouro."""
import argparse
import hashlib
import json
import time
import urllib.request
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/"
# As seis consultas com documento RREO na captura de referência.
MODES = {("4107009", 2015): "rreos", ("4123204", 2015): "rreos",
         ("4106001", 2016): "rreo", ("4112702", 2016): "rreo",
         ("4108551", 2019): "rreos", ("4117503", 2023): "rreo"}


def read(cache, code, year, kind):
    mode = MODES.get((code, year))
    # As capturas do RREO de referência usam o mesmo nome em ambas as modalidades.
    path = cache / f"{'rreo' if mode and kind == mode else kind}-{code}-{year}.json" if cache else None
    if path and path.exists():
        raw = path.read_bytes()
    else:
        if kind == "dca":
            url = f"dca?an_exercicio={year}&no_anexo=DCA-Anexo%20I-C&id_ente={code}"
        else:
            report = "RREO" if kind == "rreo" else "RREO%20Simplificado"
            url = (f"rreo?an_exercicio={year}&nr_periodo=6&co_tipo_demonstrativo={report}"
                   f"&no_anexo=RREO-Anexo%2001&co_esfera=M&id_ente={code}")
        with urllib.request.urlopen(SOURCE + url, timeout=45) as r:
            raw = r.read()
        time.sleep(.65)
    response = json.loads(raw, parse_float=Decimal)
    items = response["items"]
    if response["hasMore"] or any(str(t["cod_ibge"]) != code or int(t["exercicio"]) != year for t in items):
        raise ValueError(f"Resposta incompleta ou de outra chave em {code}/{year}")
    if path and not path.exists():
        path.write_bytes(raw)
    return items, hashlib.sha256(raw).hexdigest()


def pair(rows, kind):
    dca = kind == "dca"
    column = "Receitas Brutas Realizadas" if dca else "Até o Bimestre (c)"
    fields = ("RO1.0.0.0", "RO1.1.0.0") if dca else ("ReceitasCorrentes", "ReceitaTributaria")
    result = []
    for field in fields:
        amounts = {Decimal(t["valor"]) * 100 for t in rows if t["coluna"] == column
                   and (t["cod_conta"].startswith(field) if dca else t["cod_conta"] == field)}
        if len(amounts) > 1 or any(x != int(x) for x in amounts):
            raise ValueError(f"Valor ambíguo em {field}")
        result.append(int(amounts.pop()) if amounts else None)
    return result


def check(cache):
    if cache:
        cache.mkdir(exist_ok=True, parents=True)
    series = json.loads((ROOT / "data/iveem.json").read_bytes())
    subset = [r for r in series if "A03_DOCUMENTACAO_INCOMPLETA" in r[7]]
    books = {}
    result = []
    if len(subset) != 52:
        raise ValueError("Cobertura A03 mudou")
    for code, year, _, ff, *_ in subset:
        if year not in books:
            books[year] = json.loads((ROOT / f"data/receitas/{year}.json").read_bytes())
        method = books[year]["meta"].get(code, ["direta"])
        mode = MODES.get((code, year))
        checks = {}
        pairs = {}
        for kind in (["dca", mode] if mode else ["dca", "rreo", "rreos"]):
            rows, digest = read(cache, code, year, kind)
            if not mode and kind != "dca" and rows:
                raise ValueError(f"Há novas linhas no RREO de {code}/{year}. Reexaminar a lacuna.")
            checks[kind] = {"linhas": len(rows), "sha256": digest}
            pairs[kind] = pair(rows, kind)
        if not mode:
            gap = "RREO_sem_linhas"
        elif pairs[mode][1] is None:
            gap = "RREO_sem_RT"
        elif pairs["dca"][1] is None:
            gap = "DCA_sem_par" if pairs["dca"][0] is None else "DCA_sem_RT"
        else:
            raise ValueError(f"Rever disponibilidade do par em {code}/{year}")
        if method[0] == "direta":
            rc, rt = pairs["dca"]
            book = books[year]
            flat = book["accounts"][code]
            fields = {book["labels"][i][2]: v for i, v in zip(flat[::2], flat[1::2])}
            if [rc, rt] != [fields["rc"], fields["rt"]]:
                raise ValueError(f"Rubricas DCA divergentes em {code}/{year}")
            score = 1 - rt / rc
        elif method[0] == "rreo":
            rc, rt = pairs[mode]
            if [rc, rt] != method[1:3]:
                raise ValueError(f"Rubricas RREO divergentes em {code}/{year}")
            score = 1 - rt / rc + method[3]
        elif method[0] == "tce":
            score = 1 - method[2] / method[1]
        else:
            raise ValueError("Método sem regra de conferência")
        if abs(score - ff) > 1e-10:
            raise ValueError(f"FF divergente em {code}/{year}")
        result.append(dict(ibge=code, ano=year, lacuna=gap, calculo=method[0], fontes=checks))
    return dict(api=SOURCE, registros=len(result), lacunas=dict(Counter(r["lacuna"] for r in result)),
                calculos=dict(Counter(r["calculo"] for r in result)), verificacoes=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Diretório externo das consultas ao Tesouro")
    print(json.dumps(check(parser.parse_args().cache), indent=2, ensure_ascii=False))
