"""Concilia o derivado fiscal público com cada FF da edição R13."""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/receitas"
GROUPS = ("rt", "contr", "pat", "agro", "ind", "serv", "trans", "outras")
METHODS = {
    "direta": "Cálculo direto", "tce": "Recuperação TCE-PR", "doc": "Recuperação documental",
    "terra": "TCE-PR/SIM", "mira": "TCE-PR e Siconfi", "dca": "DCA retificada",
    "outra": "RC reconstituída", "rreo": "RREO com ajuste mediano", "interp": "Interpolação",
}
HEADER = ("versao", "codigo_ibge", "municipio", "ano", "valores_no_quadro", "rc_original_reais",
          "rt_original_reais", "transferencias_correntes_reais", "ff_direta_original",
          "ff_estudo", "procedimento", "cobertura", "residuo_total_menos_parcelas_reais",
          "nota_de_atencao", "marcas")


def require(ok, field):
    if not ok:
        raise ValueError(f"Falha na conferência de {field}")


def load(path, expected=None):
    content = path.read_bytes()
    if expected:
        require(hashlib.sha256(content).hexdigest() == expected, path.name)
    return json.loads(content)


def real(cents):
    return "" if cents is None else f"{cents / 100:.2f}".replace(".", ",")


def calculate(method, direct, year):
    key, *args = method
    require(key in METHODS, key)
    if key == "direta":
        return direct
    if key == "interp":
        start, end, low, high = args
        require(start < year < end, "intervalo")
        return low + (high - low) * (year - start) / (end - start)
    rc, rt, *extra = args
    require(type(rc) is int and rc > 0 and type(rt) is int, "tratamento")
    if key == "rreo":
        delta, years = extra
        require(years > 0 and math.isfinite(delta), "ajuste RREO")
        return 1 - rt / rc + delta
    return 1 - rt / rc


def verify():
    release = load(ROOT / "release.json")
    rows = load(ROOT / release["file"], release["sha256"])
    series = {(r[0], r[1]): r for r in rows}
    js = (ROOT / "assets/portal-catalogo.js").read_text(encoding="utf-8")
    cities = dict(json.loads(re.search(r"window\.IVEEM_CITIES=(.*);", js)[1]))
    require(len(cities) == 399 and len(rows) == len(series) == 7182, "cobertura")
    code = (ROOT / "analises/contas.js").read_text(encoding="utf-8")
    manifest = load(SOURCE / "manifesto.json", re.search(r'manifestHash="([0-9a-f]{64})"', code)[1])
    require(manifest["serie"] == release["version"] and len(manifest["anos"]) == 18, "edição")
    controls = load(ROOT / "analises/05-controles.json")
    results, divergence, cases = [], Counter(), Counter()
    for year in range(2006, 2024):
        ref, control = manifest["anos"][str(year)], controls[year-2006]
        require(ref["arquivo"] == f"{year}.json" and control["ano"] == year, year)
        data = load(SOURCE / ref["arquivo"], ref["sha256"])
        require(data["sha256"] == ref["arquivo_fonte_sha256"] == control["sha256"], year)
        require(data["stage"] == ref["coluna"], year)
        require(data["accounts"].keys() == cities.keys() and data["meta"].keys() <= cities.keys(), year)
        counts = Counter()
        for city, name in cities.items():
            line = series[city, year]
            packed, labels = data["accounts"][city], data["labels"]
            values, meta = {}, data["meta"].get(city, ["direta"])
            require(len(packed) % 2 == 0 and len(set(packed[::2])) == len(packed)//2, (year, city))
            for i, amount in zip(packed[::2], packed[1::2]):
                require(type(i) is int and 0 <= i < len(labels) and type(amount) is int
                        and abs(amount) < 2**53, (year, city))
                stage, label, key = labels[i]
                if key:
                    require(key not in values and stage == data["stage"], (year, city, key))
                    values[key] = amount
                counts["valores"] += 1
                counts["zeros"] += amount == 0
            counts["com_contas"] += bool(packed)
            rc, rt = values.get("rc"), values.get("rt")
            raw = 1 - rt / rc if rc and rc > 0 and rt is not None else None
            if raw is None:
                case = "Quadro incompleto" if packed else "Sem quadro"
            else:
                counts["com_razao"] += 1
                match = abs(raw - line[3]) <= 1e-10
                counts["iguais" if match else "diferentes"] += 1
                case = "Confere diretamente" if match else "Tratamento identificado"
                require(match == (meta[0] == "direta"), (year, city, case))
            cases[case] += 1
            ff = calculate(meta, raw, year)
            require(ff is not None and abs(ff - line[3]) <= 1e-10, (year, city, "FF"))
            diff = None if rc is None else rc - sum(values.get(key, 0) for key in GROUPS)
            if diff:
                divergence[year] += 1
                alternate = 1 - rt / (rc - diff)
                require(abs(diff) <= 46 and abs(alternate - raw) < 9.17e-11
                        and int(alternate * 10000) == int(raw * 10000), (year, city, "resíduo"))
            results.append([release["version"], city, name, year, len(packed)//2, real(rc), real(rt),
                            real(values.get("trans")), "" if raw is None else str(raw).replace(".", ","),
                            str(line[3]).replace(".", ","), METHODS[meta[0]], case, real(diff),
                            "Diferença de centavos" if diff else "", "|".join(line[7])])
        for key in ("com_contas", "valores", "zeros", "com_razao", "iguais", "diferentes"):
            require(counts[key] == control.get(key, 0), (year, key))
        require(ref["valores"] == counts["valores"] and ref["quadros"] == counts["com_contas"], year)
    require(cases == {"Confere diretamente": 7044, "Tratamento identificado": 91,
                      "Quadro incompleto": 4, "Sem quadro": 43}, cases)
    require(divergence == {2006: 10, 2007: 11, 2008: 15}, divergence)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Destino opcional da tabela de conciliação")
    options = parser.parse_args()
    table = verify()
    if options.csv:
        with options.csv.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter=";", lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows(table)
    print("18 exercícios e 7.182 FF conferidos. 7.044 pares diretos, 138 tratados e 36 resíduos de centavos.")
