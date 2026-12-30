"""Ensaios sem rede. Valores de extensão são sintéticos e só vivem em pasta temporária."""

import datetime as dt
import zipfile
import calendario_anual as cal
import pit_anual as pit
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from decimal import Decimal as D
import conciliacao_fiscal as cf
from reaplicar_fiscal import validar_fontes
from revisar_rais import resumir
import retencao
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
        cofre = self.tmp / "restrito"
        retencao.guardar(out / "fontes.json", out, cofre)
        self.assertEqual(
            (cofre / "candidato.json").read_bytes(),
            (out / "candidato.json").read_bytes(),
        )
        self.assertTrue((cofre / "comparacao.json").is_file())
        self.assertFalse((cofre / "2024").exists())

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
            fontes.extrair_rais(
                io.BytesIO(data.replace("01113;0111301", "00000;0000000").encode())
            )

    def test_leiaute_mte_2024_e_2025(self):
        csv_mte = (
            '"CNAE 2.0 Classe - Código","Ind Vínculo Ativo 31/12 - Código","Município Trab - Código","Município - Código","Remuneração","CNAE 2.0 Subclasse - Código"\n'
            '"01113","1","420010","410010","1305,50","0111301"\n'
            '"01113","0","410010","410010","0,00","0111301"\n'
            '"01113","1","410010","420010","100,00","0111301"\n'
        )
        for enc in ["utf-8-sig", "latin1"]:
            jobs = fontes.extrair_rais(io.BytesIO(csv_mte.encode(enc)))
            self.assertEqual(jobs["4100103"], {1: 1})
            self.assertEqual(sum(sum(v.values()) for v in jobs.values()), 1)

    def test_estoque_principal(self):
        exemplo = (
            '"Município - Código","Ind Vínculo Ativo 31/12 - Código","CNAE 2.0 Classe - Código","Ind Vínculo Abandonado - Código"\n'
            "410010,1,01113,0\n410010,1,01113,1\n410010,0,01113,0\n420010,1,01113,0\n"
        )
        controle = {}
        jobs = fontes.extrair_rais(io.BytesIO(exemplo.encode()), controle=controle)
        self.assertEqual(jobs["4100103"], {1: 1})
        self.assertEqual(controle, dict(ativos_antes=2, abandonados=1))
        for bad in [
            exemplo.replace("Abandonado", "Outro"),
            exemplo.replace("1113,1", "1113,9"),
        ]:
            with self.assertRaises(ValueError):
                fontes.extrair_rais(io.BytesIO(bad.encode()), controle={})

    def test_total_estadual_antes_de_retirar_administracao(self):
        rows = [
            ["Indicadores", 2023, 2024, 2025],
            ["Estoque Total", 120, 130, 150],
            ["Paraná", 12, 13, 15],
        ]
        self.assertEqual(fontes.estoque_estadual(rows, 2024), 13)
        self.assertEqual(fontes.estoque_estadual(rows, 2025), 15)
        with self.assertRaises(ValueError):
            fontes.estoque_estadual(rows, 2026)
        with self.assertRaises(ValueError):
            fontes.estoque_estadual(rows + rows[-1:], 2024)
        meta = dict(ativos_antes=17, abandonados=2, estoque=15)
        ed = dict(estoque_pr_mte=15)
        self.assertEqual(fontes.conciliar_rais(meta, ed)["estoque"], 15)
        for errado in [
            dict(ativos_antes=18),
            dict(abandonados=-1),
            dict(estoque=14),
            dict(ativos_antes=16, estoque=14),
        ]:
            with self.assertRaises(ValueError):
                fontes.conciliar_rais({**meta, **errado}, ed)

    def test_agregacao_direta_e_releitura(self):
        controle = dict(
            sha256="a" * 64, edicao="mte_ftp", ativos_antes=4000, abandonados=10
        )
        jobs = {c: {84: 1, 2: 6, 22: 3} for c in fontes.CODES}
        with patch.object(fontes, "baixar_rais", return_value=(jobs, controle)):
            valores, meta = fontes.rais(self.tmp, 2024)
        self.assertEqual(meta["sha256_arquivo_mte"], "a" * 64)
        gravado = proc.autorizado(self.tmp, 2024, "rais.csv")
        self.assertEqual(gravado["total"], 3990)
        recalc, agregado = fontes.rais(self.tmp, 2024)
        self.assertEqual(recalc, valores)
        self.assertEqual(meta["sha256"], agregado["sha256"])
        self.assertEqual(meta["estoque"], 3990)

    def test_cenario_pit_apenas_ff(self):
        from cenario_pit import comparar

        pares = {c: (100, 30) for c in fontes.CODES}
        base = {c: [c, 2024, 0.1, 0.8, 0.3, 0.4, 0.4, []] for c in fontes.CODES}
        sim = [[c, 2024, 0.1, 0.7, 0.3, 0.4, 0.375, []] for c in fontes.CODES]
        self.assertAlmostEqual(comparar(sim, base, pares)["media_absoluta"], 0.025)
        sim[0][2] += 0.1
        sim[0][6] += 0.025
        with self.assertRaisesRegex(ValueError, "fora da FF"):
            comparar(sim, base, pares)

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

    def test_calendario_virada(self):
        for y in [2026, 2027, 2028]:
            with patch.object(
                proc, "hoje", return_value=dt.date(y, 12, 31)
            ), patch.object(proc, "preparar") as mock:
                with self.assertRaisesRegex(ValueError, "encerrados"):
                    proc.executar(self.tmp / f"aberto{y}", y)
                mock.assert_not_called()

            def preparar(folder, ano, history):
                d = entradas()
                return d, {k: dict(estado="simulado") for k in d}, {}

            with patch.object(
                proc, "hoje", return_value=dt.date(y + 1, 1, 1)
            ), patch.object(proc, "preparar", preparar):
                r = proc.executar(self.tmp / f"fechado{y}", y)
                self.assertEqual(r["candidata"]["novas_linhas"], (y - 2023) * 399)
                self.assertEqual(r["candidata"]["historico_alterado"], 0)
                self.assertEqual(len(r["sha256_candidata"]), 64)
                self.assertFalse(r["publicacao_autorizada"])
            self.assertEqual(
                cal.agenda(dt.date(y, 12, 31))["primeira_tentativa"], f"{y+1}-01-05"
            )

    def test_parciais_separadas(self):
        dia = dt.date(2026, 12, 29)
        proc.salvar(self.tmp / "bcb.json", [{"data": "28/12/2026", "valor": "5.1"}])
        d = self.tmp / "mdic"
        d.mkdir()
        proc.salvar(
            d / "state.json", dict(success=True, data=[[dict(text="Paraná", id=41)]])
        )
        meses = [
            dict(year=2026, monthNumber=m, metricFOB=2, metricKG=1)
            for m in range(1, 12)
        ]
        proc.salvar(d / "mes.json", dict(success=True, data={"list": meses}))
        a = cal.andamento(self.tmp, dia)
        self.assertFalse(a["entra_no_calculo"])
        self.assertEqual(a["Comex Stat"]["meses"], 11)
        self.assertEqual(a["BCB"]["ultima_data"], "2026-12-28")
        proc.salvar(d / "mes.json", dict(success=True, data={"list": meses[1:]}))
        proc.salvar(self.tmp / "bcb.json", [dict(data="30/12/2026", valor="5.1")])
        a = cal.andamento(self.tmp, dia)
        for fonte in ["BCB", "Comex Stat"]:
            self.assertEqual(a[fonte]["estado"], "sem_confirmacao")

    def test_ensaio_sem_substituicao(self):
        def preparar(folder, ano, history):
            dados = entradas()
            del dados["FINBRA/Siconfi"]
            rows = [
                dict(ano=ano, ibge=c, dca=[100, 12] if i else None, rreo=[110, 18])
                for i, c in enumerate(fontes.CODES)
            ]
            p = folder / "conferencia-fiscal.json"
            proc.salvar(p, rows)
            meta = {
                "FINBRA/Siconfi": dict(
                    motivo="cobertura",
                    falhas=0,
                    municipios=398,
                    lacunas_dca=fontes.CODES[:1],
                    sha256=fontes.sha(p),
                )
            }
            return dados, meta, {}

        root = self.tmp / "resultados"
        with patch.object(proc, "preparar", preparar), patch.object(
            proc,
            "conferir_pit",
            return_value=({fontes.CODES[0]: [100, 30]}, dict(conferidos=1)),
        ), patch.object(proc, "andamento", return_value={}):
            r = proc.executar(root, 2025, monitorar=True)
        self.assertEqual(r["anos"][0]["teste_parcial"]["municipios"], 398)
        self.assertEqual(r["anos"][0]["pit"]["conferidos"], 1)
        self.assertEqual(r["anos"][1]["teste_parcial"]["municipios"], 398)
        self.assertNotIn("candidata", r)
        self.assertFalse((root / "candidato.json").exists())
        self.assertNotIn("linhas", r["anos"][0]["teste_parcial"])
        linhas = json.loads((root / "2024/teste-parcial.json").read_bytes())["linhas"]
        self.assertEqual([r[0] for r in linhas], fontes.CODES[1:])
        self.assertAlmostEqual(linhas[0][3], 0.88)
        cofre = self.tmp / "restrito"
        retencao.guardar(root / "fontes.json", root, cofre)
        self.assertEqual(
            sorted(p.name for p in cofre.iterdir()),
            ["2024", "2025", "fontes.json", "publico.json"],
        )
        for ano in (2024, 2025):
            self.assertEqual(
                [p.name for p in (cofre / str(ano)).iterdir()], ["teste-parcial.json"]
            )
            self.assertEqual(
                json.loads((cofre / str(ano) / "teste-parcial.json").read_bytes())[
                    "ano"
                ],
                ano,
            )
        (root / "2024/teste-parcial.json").write_text("[]")
        with self.assertRaises(ValueError):
            retencao.guardar(root / "fontes.json", root, self.tmp / "adulterado")
        self.assertFalse((self.tmp / "adulterado").exists())

    def test_ano_completo_apos_lacuna(self):
        def preparar(folder, ano, history):
            dados = entradas()
            if ano == 2024:
                del dados["VAF"]
                return dados, {}, {}
            path = folder / "conferencia-fiscal.json"
            proc.salvar(
                path, [dict(ano=ano, ibge=c, dca=[100, 20]) for c in fontes.CODES]
            )
            return (
                dados,
                {
                    "FINBRA/Siconfi": dict(
                        estado="preliminar",
                        municipios=399,
                        falhas=0,
                        lacunas_dca=[],
                        sha256=fontes.sha(path),
                    )
                },
                {},
            )

        destino = self.tmp / "saida"
        with patch.object(proc, "preparar", preparar):
            r = proc.executar(destino, 2025)
        self.assertEqual(r["anos"][1]["situacao"], "intervalo")
        self.assertNotIn("candidata", r)
        self.assertEqual(list(retencao.selecionar(r)), ["2025/teste-parcial.json"])
        self.assertEqual(r["anos"][1]["teste_parcial"]["municipios"], 399)
        self.assertFalse((destino / "candidato.json").exists())

    def test_rreo_com_falha_tecnica(self):
        def par(c, ano, folder, kind):
            if c == fontes.CODES[0] and kind == "rreo":
                raise OSError()
            return [100, 20], "hash"

        with patch.object(fontes, "par", par):
            ff, meta = fontes.siconfi(self.tmp, 2024)
        self.assertIsNone(ff)
        self.assertEqual((meta["municipios"], meta["falhas"]), (399, 1))

    def test_arquivo_incompleto_ou_adulterado(self):
        r = dict(
            referencia=proc.VERSION,
            ultimo_oficial=2023,
            serie_preservada=True,
            publicacao_autorizada=False,
            anos=[dict(ano=2024, situacao="incompleto")],
        )
        self.assertEqual(retencao.selecionar(r), {})
        r["anos"][0]["teste_parcial"] = dict(
            estado="ensaio_dca",
            municipios=397,
            sha256="0" * 64,
            publicacao_autorizada=False,
        )
        self.assertEqual(retencao.selecionar(r), {"2024/teste-parcial.json": "0" * 64})
        for k, v in [
            ("publicacao_autorizada", True),
            ("serie_preservada", False),
            ("ultimo_oficial", 2024),
        ]:
            with self.assertRaises(ValueError):
                retencao.selecionar(dict(r, **{k: v}))
        for k, v in [
            ("sha256", "desconhecido"),
            ("municipios", 399),
            ("publicacao_autorizada", True),
        ]:
            with self.assertRaises(ValueError), patch.dict(
                r["anos"][0]["teste_parcial"], {k: v}
            ):
                retencao.selecionar(r)

    def test_pit_xml_consolidado(self):
        def montar(cidade="Abatiá", ano=2024, mes=12, rt=15):
            doc = (
                "<root>"
                + "".join(
                    f'<ReceitasConsolidado nmMunicipio="{cidade}" nrMes="{mes}" nrAno="{ano}" idSumarioItem="{k}" vlRealizadoAteOMes="{v}"/>'
                    for k, v in [
                        (5020, 100),
                        (5030, rt),
                        (5040, 16),
                        (5070, -1),
                        (5360, 85),
                    ]
                )
                + "</root>"
            )
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as z:
                z.writestr("2024_410010_ReceitasConsolidado.xml", doc)
            return pit.par_pit(buf.getvalue(), 2024, "4100103")

        self.assertEqual(montar(), [10000, 1500])
        for caso in [
            dict(cidade="Curitiba"),
            dict(ano=2025),
            dict(mes=11),
            dict(rt=17),
        ]:
            with self.assertRaises(ValueError):
                montar(**caso)

    def test_faixas_mte(self):
        original = bytes(range(247)) * 1803
        p = self.tmp / "teste"
        p.write_bytes(bytes(len(original)))
        with patch.object(fontes.ftplib, "FTP") as ftp:
            mock = ftp.return_value.__enter__.return_value
            mock.size.return_value = len(original)
            sock = mock.transfercmd.return_value.__enter__.return_value
            for i in (1, 0, 2):
                f = io.BytesIO(original[i * len(original) // 3 :])
                sock.recv.side_effect = f.read
                fontes.trecho_mte(p, 2024, "teste", len(original), i)
                mock.transfercmd.assert_called_with(
                    "RETR teste", rest=i * len(original) // 3 or None
                )
            self.assertEqual(p.read_bytes(), original)
            sock.recv.side_effect = lambda n: b""
            with self.assertRaisesRegex(ValueError, "truncada"):
                fontes.trecho_mte(p, 2024, "teste", len(original), 2)
            mock.size.return_value = len(original) - 1
            with self.assertRaisesRegex(ValueError, "mudou"):
                fontes.trecho_mte(p, 2024, "teste", len(original), 2)

    def test_ensaio_nega_dca_sem_conferencia(self):
        dados = entradas()
        del dados["FINBRA/Siconfi"]
        status = {"FINBRA/Siconfi": dict(motivo="cobertura", falhas=1, sha256="0" * 64)}
        self.assertIsNone(proc.testar_parcial(self.tmp, 2024, dados, status))
        status["FINBRA/Siconfi"]["falhas"] = 0
        (self.tmp / "conferencia-fiscal.json").write_text("[]")
        with self.assertRaisesRegex(ValueError, "alterada"):
            proc.testar_parcial(self.tmp, 2024, dados, status)
        self.assertFalse((self.tmp / "teste-parcial.json").exists())

    def test_ftp_acentos(self):
        with patch.object(fontes.shutil, "which", return_value="7zz"), patch.object(
            fontes.ftplib, "FTP"
        ) as ftp:
            ftp.return_value.__enter__.return_value.nlst.return_value = [
                b"Nota \x97 MTE.pdf".decode("latin1")
            ]
            self.assertIsNone(fontes.baixar_rais(self.tmp, 2025)[0])
            self.assertEqual(ftp.call_args.kwargs["encoding"], "latin-1")

    def test_cnae_prioridade_e_conflito(self):
        cab = b"Municipio;Vinculo Ativo 31/12;CNAE 2.0 Classe;CNAE 2.0 Subclasse\n"
        ok = cab + b"410010;1;00000;0111301\n410010;1;01113;0000000\n"
        self.assertEqual(fontes.extrair_rais(io.BytesIO(ok))["4100103"], {1: 2})
        conflito = cab + b"410010;1;23117;0111301\n"
        with self.assertRaisesRegex(ValueError, "discordantes"):
            fontes.extrair_rais(io.BytesIO(conflito))
        self.assertEqual(resumir(io.BytesIO(conflito))["divisoes_discordantes"], 1)

    def test_recontagem_sem_indicador(self):
        dados = b"Municipio;Vinculo Ativo 31/12;CNAE 2.0 Classe\n410010;1;01113\n"
        r = resumir(io.BytesIO(dados))
        self.assertEqual(r["original"]["total"], 1)
        self.assertIsNone(r["principal"])
        self.assertIsNone(r["abandonados"])

    def test_ponte_estoques(self):
        dados = b"Municipio;Vinculo Ativo 31/12;CNAE 2.0 Classe;Vinculo Abandonado\n410010;1;01113;1\n410010;1;84116;0\n410010;0;23117;0\n"
        r = resumir(io.BytesIO(dados))
        self.assertEqual(
            [r["original"]["total"], r["abandonados"], r["principal"]["total"]],
            [2, 1, 1],
        )

    def test_pit_acumulado(self):
        rows = [
            dict(
                idSumarioItem=k,
                nrMes=m,
                vlRealizadoDoMes=1,
                vlRealizadoAteOMes=m,
                **{q: 12 for q in cf.QUADROS},
            )
            for k in (5020, 5030)
            for m in range(1, 13)
        ]
        cf.conferir_meses(rows, (1200, 1200))
        with self.assertRaisesRegex(ValueError, "grade mensal"):
            cf.conferir_meses(rows[1:], (1200, 1200))
        rows[0]["vlRealizadoDoMes"] = 2
        with self.assertRaisesRegex(ValueError, "acumulação"):
            cf.conferir_meses(rows, (1200, 1200))

    def test_dca_rubricas(self):
        rows = [
            dict(cod_conta=f"RO1.{c}.00.0.0", valor=v, coluna=cf.BR)
            for c, v in [("0.0.0", 10), ("1.0.0", 2), ("1.1.0", 2), ("7.0.0", 8)]
        ]
        rows.append(dict(cod_conta=rows[0]["cod_conta"], valor=10, coluna=cf.DED[-1]))
        self.assertIsNone(cf.rubricas(rows, (1000, 200))["ff_liquida_total"])
        rows[2]["valor"] = 3
        with self.assertRaisesRegex(ValueError, "identidade DCA"):
            cf.rubricas(rows, (1000, 200))

    def test_conflito_e_empate(self):
        def origem(rt, ref):
            return cf.decidir((100, 20), (100, rt), None, D(0), D(ref), (1, 1))[0]

        self.assertEqual(origem(22, ".78"), "dca_confirmada")
        self.assertEqual(origem(24, ".78"), "dca_conflito")
        self.assertEqual(origem(24, ".76"), "rreo_conflito")

    def test_lacuna_e_escala(self):
        args = (None, (100, 20), None, D(".01"), D(".80"))
        self.assertEqual(cf.decidir(*args, (1, 1)), ("rreo_lacuna", D(".81")))
        for escala in [(3, 1), (1, 4), (None, 1)]:
            with self.assertRaisesRegex(ValueError, "sem base"):
                cf.decidir(*args, escala)
        with self.assertRaisesRegex(ValueError, "sem fonte"):
            cf.decidir(None, None, None, None, None, None)
        self.assertEqual(
            cf.decidir(None, None, (100, 20), None, None, None), ("tce", D(".8"))
        )
        self.assertEqual(
            cf.decidir((100, 25), None, (100, 20), None, None, None),
            ("dca_sem_rreo", D(".75")),
        )

    def test_protecao_edicao(self):
        c = fontes.CODES[0]
        meta = dict(sha256="a", falhas=0, lacunas_dca=[c])
        controles = dict(sha256_zip={c: "b"})
        referencia = dict(**controles, sha256_conferencia="a")
        linhas = [dict(ibge=k, dca=k != c) for k in fontes.CODES]
        validar_fontes(meta, referencia, controles, linhas)
        for mod in [dict(sha256="c"), dict(falhas=1), dict(lacunas_dca=[])]:
            with self.assertRaises(ValueError):
                validar_fontes(dict(meta, **mod), referencia, controles, linhas)
        with self.assertRaisesRegex(ValueError, "PIT alterado"):
            validar_fontes(meta, referencia, dict(sha256_zip={c: "c"}), linhas)

    def test_decisoes_publicadas(self):
        from reaplicar_fiscal import AUDITORIA
        import csv
        from collections import Counter

        dados = json.loads((AUDITORIA / "fiscal.json").read_bytes())
        p = AUDITORIA / "decisoes.csv"
        self.assertEqual(fontes.sha(p), dados["sha256_decisoes"])
        with p.open(encoding="utf-8-sig") as f:
            linhas = list(csv.DictReader(f, delimiter=";"))
        self.assertEqual(len(linhas), 798)
        for item in dados["anos"]:
            ano = [r for r in linhas if int(r["ano"]) == item["ano"]]
            self.assertEqual([r["codigo_ibge"] for r in ano], fontes.CODES)
            self.assertEqual(Counter(r["origem"] for r in ano), item["origens"])
            self.assertEqual(Counter(r["decisao"] for r in ano), item["decisoes"])

    def test_repositorio(self):
        with self.assertRaises(ValueError):
            proc.externo(proc.ROOT / "data" / "novo")


if __name__ == "__main__":
    unittest.main()
