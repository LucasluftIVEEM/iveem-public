"""Conferência independente do PIT estadual. O resultado não substitui a DCA."""

import argparse
from decimal import Decimal
import io
import json
from pathlib import Path
import time
import urllib.request
import zipfile
from lxml import etree

from ciencia.reconstruir import standard
from fontes_anuais import CODES, NOMES, sha, validar

URL = "https://pit.tce.pr.gov.br/Arquivos/{}_PIT_TodosArquivos.zip"
GRUPOS = {
    5020: (5030, 5080, 5130, 5220, 5270, 5330, 5360, 5430),
    5030: (5040, 5050, 5060, 5070),
}
MAX = 5_000_000


class Faixas(io.RawIOBase):
    """Lê o diretório central e entradas específicas sem baixar o ZIP anual inteiro."""

    def __init__(self, ano):
        self.url = URL.format(ano)
        self.pos = 0
        self.inicio = -1
        self.buf = b""
        req = urllib.request.Request(self.url, headers={"Range": "bytes=0-0"})
        with urllib.request.urlopen(req, timeout=45) as r:
            validar(r.status == 206, "sem suporte a consultas parciais")
            self.tamanho = int(r.headers["Content-Range"].split("/")[-1])
            validar(
                r.headers["Content-Range"] == f"bytes 0-0/{self.tamanho}"
                and self.tamanho > 22,
                "tamanho PIT",
            )
            self.edicao = r.headers.get("ETag") or r.headers.get("Last-Modified")
            validar(self.edicao, "sem identificação da edição PIT")

    def tell(self):
        return self.pos

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.pos = [0, self.pos, self.tamanho][whence] + offset
        if not (0 <= self.pos <= self.tamanho):
            raise OSError("posição fora do ZIP")
        return self.pos

    def read(self, size=-1):
        n = self.tamanho - self.pos
        if size >= 0:
            n = min(size, n)
        validar(0 <= n <= MAX, "limite da consulta PIT")
        if not n:
            return b""
        if self.pos < self.inicio or self.pos + n > self.inicio + len(self.buf):
            fim = min(self.tamanho, self.pos + max(n, 65536)) - 1
            faixa = f"{self.pos}-{fim}"
            time.sleep(0.6)
            req = urllib.request.Request(self.url, headers={"Range": "bytes=" + faixa})
            with urllib.request.urlopen(req, timeout=45) as r:
                validar(
                    r.status == 206
                    and r.headers.get("Content-Range")
                    == f"bytes {faixa}/{self.tamanho}"
                    and (r.headers.get("ETag") or r.headers.get("Last-Modified"))
                    == self.edicao,
                    "resposta ou versão PIT",
                )
                self.buf = r.read(fim - self.pos + 2)
                validar(len(self.buf) == fim - self.pos + 1, "PIT truncado")
                self.inicio = self.pos
        i = self.pos - self.inicio
        self.pos += n
        return self.buf[i : i + n]


def par_pit(dados, ano, codigo):
    """Acumulado de dezembro no XML consolidado. Centavos, sem arredondamento."""
    nome = f"{ano}_{codigo[:6]}_ReceitasConsolidado.xml"
    with zipfile.ZipFile(io.BytesIO(dados)) as pacote:
        validar(
            pacote.namelist().count(nome) == 1
            and sum(e.file_size for e in pacote.infolist()) < 25_000_000,
            "pacote PIT",
        )
        validar(pacote.testzip() is None, "CRC do PIT")
        xml = etree.fromstring(
            pacote.read(nome), etree.XMLParser(resolve_entities=False, no_network=True)
        )
    contas = {}
    for r in xml:
        municipio = standard(r.get("nmMunicipio", ""))
        # PIT 16307, entidade 12402, usa grafia diferente do catálogo do IBGE.
        variante = (
            codigo == "4116307"
            and municipio == "MUNHOZDEMELLO"
            and r.get("idpessoa") == "12402"
        )
        validar(
            r.tag == "ReceitasConsolidado"
            and r.get("nrAno") == str(ano)
            and (NOMES.get(municipio) == codigo or variante),
            "chave PIT",
        )
        if r.get("nrMes") != "12":
            continue
        k = int(r.get("idSumarioItem"))
        cent = Decimal(r.get("vlRealizadoAteOMes")) * 100
        validar(cent.is_finite() and cent == int(cent) and k not in contas, "valor PIT")
        contas[k] = int(cent)
    for pai, filhos in GRUPOS.items():
        presentes = [contas[k] for k in filhos if k in contas]
        validar(presentes and contas.get(pai) == sum(presentes), "identidade do PIT")
    rc, rt = contas[5020], contas[5030]
    validar(0 <= rt <= rc and rc > 0, "razão PIT")
    return [rc, rt]


def conferir(pasta, ano, codigos):
    pasta.mkdir(mode=0o700, exist_ok=True, parents=True)
    pares, hashes, ausentes = {}, {}, []
    arquivo = None
    falhas = 0
    try:
        for c in codigos:
            validar(c in CODES and c not in pares, "código PIT")
            nome = f"{ano}_{c[:6]}_Receita.zip"
            local = pasta / nome
            try:
                if not local.exists():
                    if arquivo is None:
                        arquivo = zipfile.ZipFile(Faixas(ano))
                    item = arquivo.getinfo(nome)
                    validar(
                        0 < item.file_size < MAX and 0 < item.compress_size < MAX - 150,
                        "tamanho municipal",
                    )
                    arquivo.fp.seek(item.header_offset)
                    arquivo.fp.read(item.compress_size + 150)
                    bruto = arquivo.read(item)
                else:
                    validar(local.stat().st_size < MAX, "tamanho municipal")
                    bruto = local.read_bytes()
                par = par_pit(bruto, ano, c)
                if not local.exists():
                    local.write_bytes(bruto)
                pares[c] = par
                hashes[c] = sha(local)
                falhas = 0
            except (
                OSError,
                ValueError,
                ArithmeticError,
                TypeError,
                KeyError,
                zipfile.BadZipFile,
                etree.XMLSyntaxError,
            ):
                ausentes.append(c)
                falhas += 1
                if falhas >= 3:
                    ausentes.extend(
                        k for k in codigos if k not in pares and k not in ausentes
                    )
                    break
    finally:
        if arquivo is not None:
            arquivo.close()
    return pares, dict(
        ano=ano,
        solicitados=len(codigos),
        conferidos=len(pares),
        sem_confirmacao=ausentes,
        sha256_zip=hashes,
        substituicao_automatica=False,
    )


def comparar(ano, fonte, pasta):
    rows = json.loads(fonte.read_bytes())
    validar(
        sorted(r["ibge"] for r in rows if r["ano"] == ano) == CODES
        and len(rows) == 399,
        "grade fiscal",
    )
    pares, resumo = conferir(pasta, ano, CODES)
    dca, rreo, lacunas = [], [], []
    for r in rows:
        c = r["ibge"]
        if c not in pares:
            continue
        if not r.get("dca"):
            lacunas.append(c)
        for ref, lista in [
            (r.get("dca"), dca),
            (r.get("rreo") or r.get("rreos"), rreo),
        ]:
            if ref:
                rc, rt = pares[c]
                lista.append(
                    (rc == ref[0], rt == ref[1], abs(rt / rc - ref[1] / ref[0]))
                )

    def tabela(lista):
        return dict(
            pares=len(lista),
            rc_igual=sum(t[0] for t in lista),
            rt_igual=sum(t[1] for t in lista),
            ambos_iguais=sum(a and b for a, b, _ in lista),
            diferenca_ff_acima_de_002=sum(d > 0.02 for _, _, d in lista),
        )

    resumo.update(
        sha256_conferencia=sha(fonte),
        dca=tabela(dca),
        rreo=tabela(rreo),
        pit_sem_par_dca=lacunas,
    )
    return resumo


if __name__ == "__main__":
    from atualizar_bases import externo, salvar

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("ano", type=int)
    cli.add_argument("conferencia_fiscal", type=Path)
    cli.add_argument("pasta", type=Path)
    a = cli.parse_args()
    pasta = externo(a.pasta)
    saida = comparar(a.ano, a.conferencia_fiscal, pasta)
    salvar(pasta / f"pit-{a.ano}.json", saida)
    print(a.ano, saida["conferidos"], "pares verificados", saida["dca"])
