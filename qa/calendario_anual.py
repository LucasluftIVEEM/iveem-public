"""Calendário paranaense e sinais de cobertura do exercício ainda aberto."""

import datetime as dt
from zoneinfo import ZoneInfo
import json
import math
from fontes_anuais import get, sha, validar
from verificar_comex import fetch

BR = ZoneInfo("America/Sao_Paulo")


def hoje():
    return dt.datetime.now(BR).date()


def agenda(dia):
    # O primeiro dia 5 depois do encerramento é uma tentativa, sem garantia de dados.
    return dict(
        ano=dia.year,
        data_local=dia.isoformat(),
        primeira_tentativa=f"{dia.year+1}-01-05",
        situacao="em_curso",
        entra_no_calculo=False,
    )


def andamento(pasta, dia):
    # Pasta e funções próprias. A apuração anual nunca importa estes instantâneos.
    pasta.mkdir(exist_ok=True, parents=True)
    info = agenda(dia)
    y = dia.year
    try:
        p = pasta / "bcb.json"
        if not p.exists():
            p.write_bytes(
                get(
                    f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial=01%2F01%2F{y}&dataFinal={dia:%d}%2F{dia:%m}%2F{y}"
                )
            )
        rows = json.loads(p.read_bytes())
        datas = [dt.datetime.strptime(r["data"], "%d/%m/%Y").date() for r in rows]
        taxas = [float(r["valor"]) for r in rows]
        validar(
            len(set(datas)) == len(datas) > 0
            and all(d.year == y and d <= dia for d in datas)
            and all(math.isfinite(x) and x > 0 for x in taxas),
            "cotação parcial",
        )
        info["BCB"] = dict(
            estado="parcial",
            cotacoes=len(datas),
            ultima_data=max(datas).isoformat(),
            sha256=sha(p),
        )
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        info["BCB"] = dict(estado="sem_confirmacao")
    try:
        cache = pasta / "mdic"
        cache.mkdir(exist_ok=True)
        (pr,) = [
            int(r["id"]) for r in fetch(cache, "state")[0] if r["text"] == "Paraná"
        ]
        body = {
            "flow": "export",
            "monthDetail": True,
            "period": {"from": f"{y}-01", "to": f"{y}-{dia.month:02d}"},
            "filters": [{"filter": "state", "values": [pr]}],
            "details": [],
            "metrics": ["metricFOB", "metricKG"],
        }
        rows = fetch(cache, "mes", body)["list"]
        meses = sorted(int(r["monthNumber"]) for r in rows)
        validar(
            meses
            and meses == list(range(1, len(meses) + 1))
            and max(meses) <= dia.month
            and all(
                int(r["year"]) == y
                and all(str(r[k]).isdecimal() for k in body["metrics"])
                for r in rows
            ),
            "meses parciais",
        )
        info["Comex Stat"] = dict(
            estado="parcial", meses=len(meses), sha256=sha(cache / "mes.json")
        )
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError):
        info["Comex Stat"] = dict(estado="sem_confirmacao")
    return info
