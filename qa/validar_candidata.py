"""Validação local de uma série candidata. Nunca publica, substitui ou aprova a base."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import mean
from validar_painel import load, validate, COUNTS, ROOT, VERSION

DIM = ("cp", "ff", "bsof", "dext", "iveem")
EPS = 1e-10


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def validate_candidate(rows, cities, first, last):
    require(type(first) is int and type(last) is int and first == 2006 and first <= last <= 2100,
            "intervalo deve começar em 2006")
    require(type(rows) is list and len(rows) == len(cities) * (last-first+1), "cobertura")
    index = {}
    counts = Counter()
    gaps = []
    for row in rows:
        require(type(row) is list and len(row) == 8, "esquema compact-v1")
        code, year, *values, flags = row
        require(type(code) is str and code in cities and type(year) is int and first <= year <= last, "chave")
        key = code, year
        require(key not in index, "duplicata " + str(key))
        require(type(flags) is list and all(type(f) is str and f in COUNTS for f in flags)
                and len(flags) == len(set(flags)), "sinalizador não reconhecido " + str(key))
        for value in values:
            require(value is None or (type(value) in (int, float) and math.isfinite(value) and 0 <= value <= 1),
                    "valor fora de [0,1] " + str(key))
        cp, ff, bsof, dext, score = values
        # Novo tratamento de ausência exige revisão explícita do esquema.
        require(ff is not None, "FF ausente; requer revisão do esquema " + str(key))
        missing = any(v is None for v in values[:4])
        require((score is None) == missing, "ausência inconsistente " + str(key))
        require(("CNAE_INCOMPLETA" in flags) == (cp is None and bsof is None), "CNAE/flags " + str(key))
        require(("DEXT_AUSENTE" in flags) == (dext is None), "DEXT/flags " + str(key))
        require((cp is None) == (bsof is None), "CP/BSOF " + str(key))
        require((not missing) or (cp is None and bsof is None and dext is None), "padrão de lacuna novo " + str(key))
        if missing:
            gaps.append([code, year])
        else:
            require(abs(sum(values[:4])/4 - score) <= EPS, "média incoerente " + str(key))
            counts[year] += 1
        index[key] = row
    require(set(index) == {(c,y) for c in cities for y in range(first,last+1)}, "grade incompleta")
    return index, {"registros": len(index), "completos": sum(counts.values()), "completos_por_ano": dict(sorted(counts.items())),
                   "lacunas": sorted(gaps)}


def compare(base, candidate, cities, last, explanations):
    old = {(r[0],r[1]):r for r in base}
    new, coverage = validate_candidate(candidate,cities,2006,last)
    require(set(old) <= set(new), "não remover anos da referência")
    require(type(explanations) is list, "justificativas devem ser uma lista")
    notes = {}
    for item in explanations:
        require(type(item) is dict and set(item)=={"codigo_ibge_7d","ano","motivo","evidencia"},
                "justificativa fora do esquema")
        key = item["codigo_ibge_7d"],item["ano"]
        require(key in old and key not in notes and all(type(item[k]) is str and item[k].strip()
                for k in ("motivo","evidencia")), "justificativa inválida")
        notes[key] = item
    changes, maxima, count = [], [0.0]*5, Counter()
    deltas = []
    for key, before in sorted(old.items()):
        after = new[key]
        fields = []
        for i,(a,b) in enumerate(zip(before[2:7],after[2:7])):
            if a is None or b is None:
                changed = a is not b
            else:
                delta = abs(b-a)
                maxima[i] = max(maxima[i],delta)
                changed = delta > EPS
            if changed:
                fields.append(DIM[i])
                count[DIM[i]] += 1
        if before[7] != after[7] and set(before[7]) != set(after[7]):
            fields.append("flags")
            count["flags"] += 1
        if fields:
            changes.append({"codigo_ibge_7d": key[0], "ano": key[1], "campos": fields,
                            "antes": before[2:], "depois": after[2:], "justificativa": notes.get(key)})
        if before[6] is not None and after[6] is not None:
            deltas.append(abs(after[6]-before[6]))
    changed_keys = {(x["codigo_ibge_7d"],x["ano"]) for x in changes}
    require(set(notes) <= changed_keys,"justificativa sem alteração material")
    unresolved = sum(x["justificativa"] is None for x in changes)
    return {"cobertura":coverage,"novas_linhas":len(new)-len(old),
            "historico_alterado":len(changes),"historico_sem_justificativa":unresolved,
            "alteracoes_por_campo":dict(count),"maximo_absoluto":dict(zip(DIM,maxima)),
            "diferenca_media_absoluta_iveem":mean(deltas) if deltas else None,
            "alteracoes":changes,"status":"revisao_necessaria" if unresolved else "validacao_estrutural_concluida",
            "publicacao_autorizada":False}


def self_test(base,cities):
    import copy
    candidate = copy.deepcopy(base)
    report = compare(base,candidate,cities,2023,[])
    require(report["historico_alterado"]==0 and report["novas_linhas"]==0,"controle identidade")
    # Cenário artificial apenas em memória: um novo ano não é dado observado.
    extra = [[r[0],2024,*r[2:7],list(r[7])] for r in base if r[1]==2023]
    extended = compare(base,candidate+extra,cities,2024,[])
    require(extended["novas_linhas"]==399,"controle expansão")
    row = candidate[0]
    row[2] += .001
    row[6] = sum(row[2:6])/4
    changed = compare(base,candidate,cities,2023,[])
    require(changed["historico_alterado"]==1 and changed["historico_sem_justificativa"]==1,"controle mudança")
    explanation = [{"codigo_ibge_7d":row[0],"ano":row[1],"motivo":"Teste artificial","evidencia":"Cópia em memória"}]
    require(compare(base,candidate,cities,2023,explanation)["historico_sem_justificativa"]==0,"controle justificativa")
    for bad in (candidate[:-1], [candidate[1]]+candidate[1:], [row[:6]+[0.0,row[7]]]+candidate[1:],
                [row[:2]+[float("nan")]+row[3:]]+candidate[1:]):
        try:
            compare(base,bad,cities,2023,[])
        except ValueError:
            continue
        raise AssertionError("falha simulada não detectada")
    return {"casos_positivos":4,"casos_negativos":4,"status":"aprovado"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidato",type=Path)
    p.add_argument("--manifesto",type=Path)
    p.add_argument("--saida",type=Path)
    p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    base,cities=load()
    validate(base,cities)
    if a.self_test:
        print(json.dumps(self_test(base,cities),ensure_ascii=False))
        return
    require(a.candidato and a.manifesto and a.saida,"informe candidato, manifesto e saída")
    paths = [x.resolve() for x in (a.candidato,a.manifesto,a.saida)]
    require(all(ROOT not in x.parents and x != ROOT for x in paths),"use caminhos externos ao repositório")
    require(len(set(paths))==3 and not paths[2].exists(),"saída nova e distinta das entradas")
    meta=json.loads(paths[1].read_bytes())
    require(meta["status"]=="candidate" and meta["reference_version"]==VERSION and meta["schema"]=="compact-v1",
            "manifesto candidato")
    require(type(meta["version"]) is str and meta["version"].strip() and meta["version"]!=VERSION,"versão candidata")
    require(meta["sha256"]==sha(paths[0]),"hash candidato")
    required={"RAIS","FINBRA/Siconfi","Comex Stat","BCB","VAF"}
    sources=meta["sources"]
    require(type(sources) is dict and set(sources)==required,"fontes obrigatórias")
    for name, source in sources.items():
        require(type(source) is dict and all(type(source.get(k)) is str and source[k].strip()
                for k in ("edition","provenance","licensing","coverage","treatments","sha256")),
                "metadados incompletos "+name)
        require(len(source["sha256"])==64 and all(c in "0123456789abcdef" for c in source["sha256"]),"hash de fonte "+name)
    require(meta["first_year"]==2006,"ano inicial")
    report=compare(base,json.loads(paths[0].read_bytes()),cities,meta["last_year"],meta["historical_changes"])
    report.update({"versao_referencia":VERSION,"versao_candidata":meta["version"],"sha256_candidato":meta["sha256"],
                   "nota":"Metadados declarados não certificam autenticidade dos insumos. Revisão científica e legal obrigatória."})
    paths[2].write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(report["status"])
    if report["historico_sem_justificativa"]:
        raise SystemExit(1)


if __name__=="__main__":
    main()
