"""Reconsulta oficial de insumos públicos. Não altera o painel nem republica microdados.
Referência: médias anuais/contagens e hashes anotados na matriz de auditoria A15 de 02/11/2026.
A comparação BCB é numérica, não identidade de cada cotação histórica. MDIC: igualdade binária
com hash documentado; divergência não prova alteração material dos agregados.
"""
import hashlib
import json
import csv
import io
import datetime as dt
from decimal import Decimal, localcontext
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BCB = [[2006,249,"2.177107228916"],[2007,250,"1.948307600000"],[2008,254,"1.837467322835"],[2009,250,"1.993549200000"],[2010,251,"1.759307171315"],[2011,251,"1.674634262948"],[2012,251,"1.954991633466"],[2013,253,"2.160507509881"],[2014,253,"2.354715810277"],[2015,250,"3.338696000000"],[2016,251,"3.483327091633"],[2017,249,"3.192545381526"],[2018,250,"3.655784400000"],[2019,253,"3.946118577075"],[2020,251,"5.157772908367"],[2021,251,"5.395560557769"],[2022,251,"5.165482470120"],[2023,249,"4.995348192771"]]
MDIC = [[2006,"fd1a85f5c5bb934c8b4c75315917d58b337d7a8a5dfe721f9d067e23b504af83"],[2007,"cfb3d975c74bbf9aaab35e3161f3d2b5d142c761e0773f59afa311a2b754b500"],[2008,"a943472d865eab8155a5a313cb6877efd8968ce7aabd2644f1fbafa00b980236"],[2009,"145969f3a17680f856c23f023b7ac87e5ff538c3a5b9f437c6ffd63b1c9e953c"],[2010,"db09b60f9bf139d91fa238ef85edb104b9693c4a26b79406679a8c7b43e3c9c0"],[2011,"62a0c0f924d2f9f77076685a9e97dbbcb93794f6f5908deab384839f1fe83c4d"],[2012,"c374f44023536aa05ac0ed2f301815096b865d5ef4dd5b048f9cb8bbf9de9dd8"],[2013,"8f15637577c621819ddda86493cea835f671deb4a09d8773d6cae760eda39a67"],[2014,"65c9e7383773d1e645d3109e58f89ae61762881f5eb997a046d746710293c731"],[2015,"b30d61c594e7011e17daab1ab7a85d3ce68f79f7d35b4ccfd286b5336eb0e6f3"],[2016,"ab3205c2935ba326028649f69f32b0f5df1760a69b718b1c1ef43036c0408991"],[2017,"852428ab18b90176ae8c084267874ea21022e9784933c51d5b23b16e13bf2ca3"],[2018,"65b3eaeb17f74e466258e50347bc308cf916a7b1076e81d3f71eb337c98dfdd9"],[2019,"9bcbe49655224ed4318f858a1f12b2b653376e88711cbbf55169e654ffc4a95c"],[2020,"03e9f20049b934a6fdd3a224e52088e8bdf3ce8e1640caa70a72771beee11d2f"],[2021,"cd2948840e42585b1ac0f8c0d2b69fe13a187a0202d32e5d592f7d85024f5e03"],[2022,"251132c83074c5069cfec8e2c2375d328642aaf583a4125214682f66c4540af8"],[2023,"be8b153fc1af15a1cac3f5987d3f3c52c22264e5c88f120a9a497f59679eef3d"]]
now = dt.datetime.now(dt.timezone.utc).isoformat()
def request(url, timeout=40):
    return urlopen(Request(url, headers={"User-Agent":"IVEEM-reproducibility-audit/1.0","Accept-Encoding":"identity"}), timeout=timeout)
def bcb(row):
    year, n, archived = row
    url = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?" + urlencode({"formato":"json","dataInicial":f"01/01/{year}","dataFinal":f"31/12/{year}"})
    out = {"year":year,"source":"BCB SGS 1","url":url,"archived_count":n,"archived_mean":archived}
    try:
        with request(url) as response:
            raw = response.read(2_000_001)
            assert response.status == 200 and len(raw) <= 2_000_000
        records=json.loads(raw)
        dates=[dt.datetime.strptime(x["data"], "%d/%m/%Y").date() for x in records]
        assert len(dates)==len(set(dates)) and all(d.year==year for d in dates)
        vals=[Decimal(x["valor"]) for x in records]
        assert vals and all(x.is_finite() and x>0 for x in vals)
        with localcontext() as ctx:
            ctx.prec=40
            mean=sum(vals)/len(vals)
            delta=abs(mean-Decimal(archived))
        out.update(count=len(vals), mean=str(mean), difference=str(delta), first=str(min(dates)), last=str(max(dates)), min=str(min(vals)), max=str(max(vals)), sha256_response=hashlib.sha256(raw).hexdigest(), status="numeric_match" if len(vals)==n and delta<=Decimal("0.000000000001") else "different")
    except Exception as exc:
        out.update(status="unverified", error=f"{type(exc).__name__}: {exc}")
    print(json.dumps(out,ensure_ascii=False),flush=True)
    return out
def mdic(row):
    year, archived = row
    url=f"https://balanca.mdic.gov.br/balanca/bd/comexstat-bd/mun/EXP_{year}_MUN.csv"
    out={"year":year,"source":"MDIC Comex Stat","url":url,"archived_sha256":archived}
    try:
        sha=hashlib.sha256()
        n=0
        start=dt.datetime.now(dt.timezone.utc)
        # Somente HTTPS com verificação normal de certificado, inclusive redirecionamentos.
        try:
            response=request(url, timeout=40)
        except Exception as primary:
            out["primary_error"]=f"{type(primary).__name__}: {primary}"
            legacy=url.replace("balanca.mdic.gov.br","balanca.economia.gov.br")
            out["fallback_url"]=legacy
            response=request(legacy,timeout=40)
        with response:
            from urllib.parse import urlsplit
            effective=urlsplit(response.geturl())
            assert effective.scheme=="https" and effective.hostname in {"balanca.mdic.gov.br","balanca.economia.gov.br","www.balanca.economia.gov.br"},response.geturl()
            out["effective_url"]=response.geturl()
            assert response.status==200
            content_type=response.headers.get("Content-Type","")
            last_modified=response.headers.get("Last-Modified")
            first=response.read(65536)
            header=first.split(b"\n",1)[0].decode("utf-8-sig").strip().replace('"',"")
            assert header.split(";")==["CO_ANO","CO_MES","SH4","CO_PAIS","SG_UF_MUN","CO_MUN","KG_LIQUIDO","VL_FOB"],header
            sha.update(first);n+=len(first)
            while chunk:=response.read(1024*1024):
                sha.update(chunk);n+=len(chunk)
                if n>800_000_000 or (dt.datetime.now(dt.timezone.utc)-start).total_seconds()>150:
                    raise RuntimeError("limite de tamanho/tempo")
            declared=response.headers.get("Content-Length")
            if declared:
                assert n==int(declared), "resposta truncada"
        digest=sha.hexdigest()
        out.update(bytes=n, sha256_current=digest, last_modified=last_modified, content_type=content_type, status="binary_match" if digest==archived else "different")
    except Exception as exc:
        out.update(status="unverified",error=f"{type(exc).__name__}: {exc}")
    print(json.dumps(out,ensure_ascii=False),flush=True)
    return out
with ThreadPoolExecutor(max_workers=3) as pool:
    fx=list(pool.map(bcb,BCB))
(ROOT/"qa"/"bcb-audit.json").write_text(json.dumps({"retrieved_utc":now,"reference":"A15 (02/11/2026)","source":"BCB SGS 1 — ODbL 1.0","comparison":"count and mean; tolerance 1e-12 R$/US$; no binary equivalence claimed","records":fx},ensure_ascii=False,indent=2),encoding="utf-8")
print("BCB numeric_match:",sum(x["status"]=="numeric_match" for x in fx),"/",len(fx),flush=True)
with ThreadPoolExecutor(max_workers=2) as pool:
    trade=list(pool.map(mdic,MDIC))
(ROOT/"qa"/"mdic-audit.json").write_text(json.dumps({"retrieved_utc":now,"reference":"A15 (02/11/2026)","source":"MDIC official municipal exports","comparison":"SHA-256 of current response versus recorded archival hash; no raw CSV redistributed","records":trade},ensure_ascii=False,indent=2),encoding="utf-8")
print("MDIC binary_match:",sum(x["status"]=="binary_match" for x in trade),"/",len(trade),flush=True)
