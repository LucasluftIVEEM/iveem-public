"""Confronta as respostas que foram lidas com a versão atual e testa evidências quantitativas."""

import argparse
import csv
import io
import json
import subprocess
import tempfile
from pathlib import Path
from statistics import mean
from validar_painel import ROOT, load, validate


def exigir(ok, msg):
    if not ok:
        raise ValueError(msg)


def ler(path):
    return json.loads((ROOT / path).read_bytes())


def catalogo():
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "catalogo.csv"
        subprocess.run(["node", "qa/marie_numeros.cjs", file], cwd=ROOT, check=True)
        with file.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f, delimiter=";"))
    exigir(len(rows) == len({(r["id"], r["idioma"]) for r in rows}) == 4296, "idiomas")
    return {
        r["id"]: (r["pergunta"], r["resposta"]) for r in rows if r["idioma"] == "pt-BR"
    }


def provas():
    painel, municipios = load()
    validate(painel, municipios)
    t = ler("ciencia/01-tabelas.json")
    for y in range(2006, 2024):
        vals = [r[6] for r in painel if r[1] == y and r[6] is not None]
        exigir(abs(mean(vals) - t["T1"][str(y)][0]) < 1e-10, f"média {y}")
    exigir(
        len(t["T7"]) == 3 and all(v[1] > 0.05 for v in t["T7"].values()), "B07/B42/A39"
    )
    p = t["T9_11_14_15_16"]["principal"]["0"]
    exigir(p["p"] < 0.05 < min(p["p_regional"]), "B47/B58")
    thresholds = json.loads(
        (ROOT / "analises/limiares.js").read_text().strip().split("=", 1)[1].rstrip(";")
    )
    exigir(
        thresholds["n"] == 3591
        and thresholds["limiares"] == [0.01, 0.02, 0.03, 0.04, 0.05]
        and [sum(row[:2]) for row in thresholds["decisoes"]] == [206, 88, 53, 36, 30],
        "A40",
    )
    a = ler("analises/03-tabela10.json")
    exigir(a["reamostragens_por_caso"] == 1000 and len(a["resultados"]) == 9, "A41")
    for r in a["resultados"]:
        exigir(r["semente"] == 20260813 + r["ano"] + r["limiar"], "A41")
    for rt in (0, 20):
        antes, depois = 1 - rt / 100, 1 - rt / 120
        exigir((antes == depois) if not rt else (antes < depois), "M044")
    exigir(abs((0.8**2 + 0.2**2) - 0.68) < 1e-12 and 2 * 0.5**2 == 0.5, "B31")


def matriz(data, catalog):
    itens = data["itens"]
    exigir(len(itens) == 358 and itens.keys() == catalog.keys(), "cobertura")
    exigir(
        len({r["parecer"] for r in itens.values()}) == len(itens), "parecer repetido"
    )
    fontes = data["fontes"]
    for key, (name, url) in fontes.items():
        exigir(name and url.startswith(("/", "https://")), key)
        local = url.removeprefix(
            "https://github.com/LucasluftIVEEM/iveem-public/blob/main/"
        )
        if local.startswith("https://"):
            continue
        path, _, anchor = local.partition("#")
        file = ROOT / path.lstrip("/")
        if file.is_dir():
            file /= "index.html"
        exigir(
            file.is_file() and (not anchor or f'id="{anchor}"' in file.read_text()), url
        )
    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter=";", lineterminator="\n")
    writer.writerow(
        [
            "ID",
            "Pergunta",
            "Origem",
            "Alcance",
            "Resposta conferida",
            "Parecer técnico",
            "Referências",
            "Data",
            "Texto alterado nesta rodada",
        ]
    )
    for key, r in itens.items():
        exigir(
            (r["pergunta"], r["resposta"]) == catalog[key],
            "Revisar o texto alterado de " + key,
        )
        exigir(r["referencias"] and len(r["parecer"]) > 35 and r["origem"], key)
        urls = []
        for ref in r["referencias"]:
            name, url = fontes[ref]
            if url.startswith("/"):
                url = "https://iveem.com.br" + url
            urls.append(name + " — " + url)
        writer.writerow(
            [
                key,
                r["pergunta"],
                r["origem"],
                "Revisão interna assistida por IA · pt-BR",
                r["resposta"],
                r["parecer"],
                " | ".join(urls),
                data["data"],
                "sim" if key in data["mudancas"] else "não",
            ]
        )
    return ("\ufeff" + out.getvalue()).encode()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--gerar-csv", action="store_true")
    args = cli.parse_args()
    data = ler("verificacao/marie.json")
    raw = matriz(data, catalogo())
    provas()
    path = ROOT / "analises/03-matriz.csv"
    if args.gerar_csv:
        path.write_bytes(raw)
    exigir(raw == path.read_bytes(), "CSV divergente")
    print("358 respostas pt-BR conferidas com os pareceres e o CSV.")
