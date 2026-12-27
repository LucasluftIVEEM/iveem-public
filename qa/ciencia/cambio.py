"""Reconsulta o SGS 1 do BCB, sem sobrescrever uma coleta anterior."""

import sys, json, time, datetime as dt, urllib.request as web
from pathlib import Path


def collect(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for year in range(2006, 2024):
        url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial=01%2F01%2F{year}&dataFinal=31%2F12%2F{year}"
        target = folder / f"{year}.json"
        if not target.exists():
            for n in range(4):
                try:
                    content = web.urlopen(url, timeout=35).read()
                    rows = json.loads(content)
                    if (
                        not 230 < len(rows) < 265
                        or len({r["data"] for r in rows}) != len(rows)
                        or not all(
                            dt.datetime.strptime(r["data"], "%d/%m/%Y").year == year
                            and float(r["valor"]) > 0
                            for r in rows
                        )
                    ):
                        raise ValueError(year)
                    target.write_bytes(content)
                    print(year, len(rows), flush=True)
                    break
                except Exception as e:
                    print(year, e, flush=True)
                    if n == 3:
                        raise
                    time.sleep(2**n)
            time.sleep(0.3)


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
