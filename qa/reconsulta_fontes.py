"""Reconsulta histórica em ambiente descartável; não publica nem promove uma série.

Os scripts existentes são a referência das consultas. Uma falha pode significar
indisponibilidade, mudança de esquema ou revisão de dados, não erro do IVEEM.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
from decimal import Decimal, localcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(*args):
    cmd = [sys.executable, *map(str, args)]
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=1000)
    if result.returncode:
        raise RuntimeError((result.stderr + "\n" + result.stdout)[-6000:])
    return result.stdout


def bcb(cache):
    execute(ROOT / "qa/ciencia/cambio.py", cache)
    reference = read(ROOT / "ciencia/01-reconstrucao.json")["anos"]
    records = []
    with localcontext() as ctx:
        ctx.prec = 40
        for item in reference:
            y = item["ano"]
            path = cache / f"{y}.json"
            rows = read(path)
            mean = sum(Decimal(r["valor"]) for r in rows) / len(rows)
            delta = abs(mean - Decimal(str(item["cambio"])))
            records.append(dict(ano=y, cotacoes=len(rows), media=str(mean),
                                diferenca=str(delta), sha256=digest(path),
                                confere=len(rows) == item["cotacoes"] and delta <= Decimal("1e-12")))
    return dict(confere=all(r["confere"] for r in records), anos=records,
                criterio="Contagem e média anual; não certifica cada cotação.")


def ibge(cache):
    data = ROOT / "ciencia/ibge.json"
    meta = ROOT / "ciencia/02-fontes.json"
    original, original_meta = data.read_bytes(), meta.read_bytes()
    try:
        execute(ROOT / "qa/ciencia/ibge.py", cache)
        old, new = json.loads(original), read(data)
        codes = set(old) | set(new)
        changed = sorted(c for c in codes if old.get(c) != new.get(c))
        old_hash = json.loads(original_meta)["sha256"]
        if hashlib.sha256(original).hexdigest() != old_hash:
            raise ValueError("Manifesto de referência do IBGE inconsistente")
        return dict(confere=not changed, municipios_alterados=len(changed),
                    codigos_alterados=changed, sha256_atual=digest(data),
                    sha256_referencia=old_hash, fontes_atualizadas=read(meta)["fontes"],
                    criterio="Igualdade dos agregados municipais; alterações de bytes não bastam.")
    finally:
        data.write_bytes(original)
        meta.write_bytes(original_meta)


def comex(cache):
    result = json.loads(execute(ROOT / "qa/verificar_comex.py", "--cache", cache))
    return dict(confere=result["pares"] == 7182 and result["divergencias"] == 0,
                resultado=result, criterio="FOB e kg por município e ano, por totais e hashes.")


def siconfi(cache):
    result = json.loads(execute(ROOT / "qa/verificar_siconfi.py", "--cache", cache))
    return dict(confere=result["registros"] == 52, resultado=result,
                criterio="Somente os 52 confrontos A03, não todas as contas municipais.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonte", choices=["bcb", "ibge", "comex", "siconfi"])
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    folder = args.destino.resolve()
    if folder == ROOT or ROOT in folder.parents:
        parser.error("Use um diretório externo à cópia de trabalho")
    folder.mkdir(parents=True, exist_ok=True)
    cache = folder / "cache"
    if cache.exists():
        parser.error("Use um diretório de coleta novo, sem cache prévio")
    reference = read(ROOT / "release.json")
    output = dict(fonte=args.fonte, coletado_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                  serie_referencia=reference["version"], status="nao_verificado")
    try:
        result = globals()[args.fonte](cache)
        output.update(result)
        output["status"] = "confere" if result["confere"] else "revisao_necessaria"
    except Exception as exc:
        output["erro"] = f"{type(exc).__name__}: {exc}"
    finally:
        # Não confundir uma revisão/indisponibilidade da fonte com alteração da série.
        unchanged = digest(ROOT / reference["file"]) == reference["sha256"]
        output["serie_preservada"] = unchanged
        if not unchanged:
            output["status"] = "falha_integridade"
        (folder / "relatorio.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as f:
                f.write(f"## Reconsulta {args.fonte}\n\nStatus: **{output['status']}**. Série preservada: {unchanged}.\n")
        print(args.fonte, output["status"], flush=True)
    return 0 if output["status"] == "confere" else 1


if __name__ == "__main__":
    sys.exit(main())
