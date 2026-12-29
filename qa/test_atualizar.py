"""Ensaios sem rede. Valores de extensão são sintéticos e só vivem em pasta temporária."""

import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import atualizar_bases as proc
import fontes_anuais as fontes
from validar_painel import load, validate


def entradas():
    # Razões e valores fictícios para exercitar a estrutura, sem imputar observações reais.
    return {
        "RAIS": dict.fromkeys(fontes.CODES, (0.2, 0.4, 0.5)),
        "BCB": 5,
        "VAF": dict.fromkeys(fontes.CODES, 10000),
        "FINBRA/Siconfi": dict.fromkeys(fontes.CODES, 0.8),
        "Comex Stat": dict.fromkeys(fontes.CODES, 500),
    }


class Atualizacao(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_fluxo(self):
        def preparar(folder, ano, history):
            data = entradas()
            return data, {k: {"estado": "simulado"} for k in data}, {}

        out = self.tmp / "saida"
        with patch.object(proc, "preparar", preparar):
            res = proc.executar(out, 2024)
        self.assertEqual(
            res["candidata"], dict(ate=2024, novas_linhas=399, historico_alterado=0)
        )
        self.assertFalse(res["publicacao_autorizada"])
        self.assertTrue(res["serie_preservada"])
        self.assertTrue((out / "comparacao.json").exists())
        with self.assertRaises(FileExistsError):
            proc.executar(out, 2024)
        validate(*load())

    def test_ano_ausente(self):
        def preparar(folder, ano, history):
            data = entradas()
            if ano == 2024:
                del data["VAF"]
            return data, {}, {}

        with patch.object(proc, "preparar", preparar):
            r = proc.executar(self.tmp / "saida", 2025)
        self.assertEqual(
            [a["situacao"] for a in r["anos"]], ["incompleto", "intervalo"]
        )
        self.assertNotIn("candidata", r)
        self.assertFalse((self.tmp / "saida/candidato.json").exists())

    def test_limites(self):
        data = entradas()
        data["Comex Stat"][fontes.CODES[0]] = 10000000
        with self.assertRaisesRegex(ValueError, "reestimar_limites"):
            proc.calcular(2024, data, {})

    def test_rejeita_alteracao(self):
        f = self.tmp / "rais.csv"
        f.write_text("teste")
        proc.salvar(
            self.tmp / "rais.csv.json",
            dict(
                ano=2024,
                sha256=fontes.sha(f),
                proveniencia="a",
                licenca="b",
                tratamento="c",
            ),
        )
        proc.autorizado(self.tmp, 2024, "rais.csv")
        f.write_text("alterado")
        with self.assertRaises(ValueError):
            proc.autorizado(self.tmp, 2024, "rais.csv")

    def test_rais(self):
        data = "Município;Vínculo Ativo 31/12;CNAE 2.0 Classe;CNAE 2.0 Subclasse\n410010;1;01113;0111301\n410010;0;23117;2311700\n420010;1;11112;1111200\n"
        jobs = fontes.extrair_rais(io.BytesIO(data.encode("latin1")))
        self.assertEqual(jobs["4100103"], {1: 1})
        with self.assertRaises(ValueError):
            fontes.extrair_rais(io.BytesIO(data.replace("01113;", "00000;").encode()))

    def test_rais_duplicada(self):
        header = "ano;codigo_ibge_7d;divisao_cnae;vinculos_ativos\n"
        (self.tmp / "rais.csv").write_text(header + "2024;4100103;11;80\n" * 2)
        with self.assertRaises(ValueError):
            fontes.rais(self.tmp, 2024)

    def test_cambio(self):
        proc.salvar(self.tmp / "bcb.json", [dict(data="01/01/2024", valor=5)] * 249)
        with self.assertRaises(ValueError):
            fontes.bcb(self.tmp, 2024)

    def test_fiscal(self):
        # Mesmo com RREO válido, não substituir a receita bruta ausente.
        def par(c, ano, folder, kind):
            return (
                None if kind == "dca" and c == fontes.CODES[0] else [100, 20]
            ), "hash"

        with patch.object(fontes, "par", par):
            ff, meta = fontes.siconfi(self.tmp, 2024)
        self.assertIsNone(ff)
        self.assertEqual(meta["municipios"], 398)
        self.assertEqual(meta["sem_dca_com_rreo"], 1)

    def test_vaf(self):
        (self.tmp / "vaf.html").write_bytes(
            "<html>Não existe índice definitivo para o ano solicitado</html>".encode(
                "latin1"
            )
        )
        v, meta = fontes.sefa(self.tmp, 2025)
        self.assertIsNone(v)
        self.assertEqual(meta["motivo"], "sem_definitivo")

    def test_vaf_emissao(self):
        p = self.tmp / "vaf.html"
        valores = {c: i + 1 for i, c in enumerate(fontes.CODES)}

        def extracao(hora, amostra):
            p.write_text("<html>Definitivo " + hora + "</html>")
            with patch.object(fontes, "vaf", return_value=amostra):
                return fontes.sefa(self.tmp, 2024)[1]

        inicio = extracao("08:30", valores)
        fim = extracao("08:31", dict(reversed(list(valores.items()))))
        self.assertNotEqual(inicio["sha256"], fim["sha256"])
        self.assertEqual(inicio["sha256_valores"], fim["sha256_valores"])
        valores[fontes.CODES[23]] += 1
        self.assertNotEqual(
            inicio["sha256_valores"], extracao("08:32", valores)["sha256_valores"]
        )
        valores.pop(fontes.CODES[0])
        with self.assertRaises(ValueError):
            fontes.assinatura_vaf(valores)

    def test_comex(self):
        def fetch(cache, k, query=None):
            if k == "city":
                return [[dict(id=c, text=c + " - PR") for c in fontes.CODES]]
            if k == "state":
                return [[dict(id=42, text="Paraná")]]
            if k == "mes":
                return {
                    "list": [
                        dict(monthNumber=m, year=2024, metricFOB=2, metricKG=3)
                        for m in range(1, 13)
                    ]
                }
            return {
                "list": [
                    dict(
                        noMunMinsgUf=fontes.CODES[0] + " - PR",
                        year=2024,
                        metricFOB=23,
                        metricKG=36,
                    )
                ]
            }

        with patch.object(fontes, "fetch", fetch), self.assertRaisesRegex(
            ValueError, "total mensal"
        ):
            fontes.comex(self.tmp, 2024)

    def test_repositorio(self):
        with self.assertRaises(ValueError):
            proc.externo(proc.ROOT / "data" / "novo")


if __name__ == "__main__":
    unittest.main()
