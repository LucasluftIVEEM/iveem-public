"""Valida sem rede e sem gravação a edição de divulgação do IVEEM de 22/12/2026."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import json
import math
import re

ROOT = Path(__file__).resolve().parents[1]
VERSION = "2026.12.22-r13-recup.1"
HASH = "79fab0daaec6c3aeb8583769d79d39ef2cab8ae5045b7c7563de9ccf1956c9c8"
FIELDS = "codigo_ibge_7d ano cp ff bsof dext iveem flags".split()
YEARS = range(2006, 2024)
GAPS = {(c, 2008) for c in ("4107553", "4117255", "4118501")}
A06 = ("4102802", 2014)
COUNTS = {"RAIS_ESOCIAL":798, "CLASSIFICACAO_FISCAL_2018":399,
          "FF_INTERPOLADA":15,"A03_DOCUMENTACAO_INCOMPLETA":52,"FF_RECUPERADA":2,
          "FF_AJUSTADA":3,"A06_CENARIO_NAO_INCORPORADO":1,"CNAE_INCOMPLETA":3,"DEXT_AUSENTE":3}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def catalog():
    text = (ROOT / "assets/portal-catalogo.js").read_text(encoding="utf-8")
    entries, _ = json.JSONDecoder().raw_decode(text.split("window.IVEEM_CITIES=",1)[1].lstrip())
    codes = dict(entries)
    require(len(entries) == len(codes) == len(set(codes.values())) == 399, "catálogo")
    require(all(re.fullmatch("41[0-9]{5}",c) and n.strip() for c,n in entries), "código ou nome")
    return codes

def validate(rows, cities):
    require(type(rows) is list and len(rows)==7182, "número de linhas")
    counts, keys, complete = Counter(), set(), Counter()
    worst, flagged = 0, 0
    for i,row in enumerate(rows,1):
        require(type(row) is list and len(row)==8, f"linha {i} fora do esquema")
        code, year, cp, ff, bsof, dext, score, flags = row
        key = code,year
        require(type(code) is str and code in cities and type(year) is int and year in YEARS,f"chave {i}")
        require(key not in keys, f"duplicata {key}")
        keys.add(key)
        require(type(flags) is list and all(type(v) is str and v in COUNTS for v in flags)
                and len(set(flags))==len(flags), f"sinalizadores {key}")
        flagged += bool(flags)
        counts.update(flags)
        for name, present in [('RAIS_ESOCIAL',year>=2022),('CLASSIFICACAO_FISCAL_2018',year==2018),
                              ('A06_CENARIO_NAO_INCORPORADO',key==A06),('CNAE_INCOMPLETA',key in GAPS),
                              ('DEXT_AUSENTE',key in GAPS)]:
            require((name in flags)==present,f"{name} {key}")
        if 'FF_AJUSTADA' in flags or 'FF_RECUPERADA' in flags:
            require('A03_DOCUMENTACAO_INCOMPLETA' in flags, f"A03 {key}")
        for j,v in enumerate(row[2:7],2):
            if key in GAPS and j!=3:
                require(v is None,f"ausência esperada {key}")
            else:
                require(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1,f"{FIELDS[j]} {key}")
        if key==A06:
            require(abs(ff-.89804080904538885)<1e-10 and abs(score-.51988687406782175)<1e-10,"cenário A06")
        if key not in GAPS:
            error=abs(sum((cp,ff,bsof,dext))/4-score)
            require(error<=1e-10,f"média {key}")
            worst=max(worst,error)
            complete[year]+=1
    require(keys=={(c,y) for c in cities for y in YEARS}, "grade incompleta")
    require(counts==COUNTS and sum(complete.values())==7179,"totais de controle")
    return {"versao":VERSION,"municipios":len(cities),"linhas":len(keys),"completos":sum(complete.values()),
            "erro_maximo_media":worst,"completos_por_ano":dict(sorted(complete.items())),
            "ausencias":[[c,cities[c],y] for c,y in sorted(GAPS)],"linhas_sinalizadas":flagged,
            "sinalizadores":dict(sorted(counts.items()))}

def load():
    m = json.loads((ROOT/"release.json").read_bytes())
    require((m["version"],m["status"],m["schema"],m["fields"])==(VERSION,"released","compact-v1",FIELDS), "manifesto")
    require(m["file"]=="data/iveem.json" and m["rows"]==7182 and m["complete"]==7179, "cobertura")
    raw=(ROOT/m["file"]).read_bytes()
    require(sha256(raw).hexdigest()==m["sha256"]==HASH, "SHA-256")
    return json.loads(raw),catalog()

def negative_tests(rows,cities):
    # Altera apenas uma linha de cada cópia em memória. Não usa o hash para detectar defeitos semânticos.
    gap = next(i for i,r in enumerate(rows) if tuple(r[:2]) in GAPS)
    a06 = next(i for i,r in enumerate(rows) if tuple(r[:2])==A06)
    fiscal = next(i for i,r in enumerate(rows) if "FF_INTERPOLADA" in r[7])
    tests=[(0,0,"0000000"),(0,1,rows[1][1]),(0,1,2006.0),(0,2,False),(0,2,float("nan")),
           (0,3,1.1),(0,4,None),(0,5,-.001),(0,6,.1),(0,7,["SEM_FONTE"]),
           (0,7,["FF_AJUSTADA"]*2),(gap,6,0),(gap,3,None),(fiscal,7,[]),(a06,3,.900388031697784)]
    for i,col,v in tests:
        work=rows.copy()
        work[i]=rows[i].copy()
        work[i][col]=v
        try:
            validate(work,cities)
        except ValueError:
            continue
        raise AssertionError(f"Falha não detectada em {i}, coluna {col}")
    return len(tests)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--testar",action="store_true")
    rows,cities=load()
    result=validate(rows,cities)
    if parser.parse_args().testar:
        result["falhas_simuladas_detectadas"]=negative_tests(rows,cities)
    print(json.dumps(result,indent=2,ensure_ascii=False))
