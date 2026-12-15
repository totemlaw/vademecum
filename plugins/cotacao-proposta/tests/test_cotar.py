"""Rode com: python3 -m unittest discover -s tests"""
import datetime as dt
import json
import pathlib
import sys
import tempfile
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
SKILL = AQUI.parent / "skills" / "cotar-e-propor"
sys.path.insert(0, str(SKILL / "scripts"))

import cotar as c  # noqa: E402

TABELA = json.loads((SKILL / "tabela-modelo.json").read_text(encoding="utf-8"))


class ExtensoTest(unittest.TestCase):
    def test_valores(self):
        casos = {
            300: "trezentos reais", 570: "quinhentos e setenta reais", 855: "oitocentos e cinquenta e cinco reais",
            1000: "mil reais", 1500: "mil e quinhentos reais", 1990: "mil novecentos e noventa reais",
            2412.5: "dois mil quatrocentos e doze reais e cinquenta centavos", 100: "cem reais",
            1_000_000: "um milhão de reais", 21_000: "vinte e um mil reais", 1: "um real",
        }
        for v, esperado in casos.items():
            with self.subTest(v=v):
                self.assertEqual(c.valor_extenso(v), esperado)

    def test_formato(self):
        self.assertEqual(c.fmt_valor(1710), "1.710,00")
        self.assertEqual(c.fmt_valor(2412.5), "2.412,50")


class CotacaoTest(unittest.TestCase):
    def s(self, chave):
        return c.achar_servico(TABELA, chave)

    def test_faixa_do_servico(self):
        r = c.cotar(TABELA, self.s("S01"))
        self.assertEqual((r["faixa"], r["total"], r["prazo_dias_uteis"]), (1, 300, 2))
        self.assertIsNone(r["motivo_faixa"])

    def test_paginas_sobem_a_faixa(self):
        self.assertEqual(c.cotar(TABELA, self.s("S01"), paginas=6)["faixa"], 2)
        self.assertEqual(c.cotar(TABELA, self.s("S01"), paginas=15)["faixa"], 2)
        self.assertEqual(c.cotar(TABELA, self.s("S01"), paginas=16)["faixa"], 3)

    def test_valor_sobe_a_faixa(self):
        r = c.cotar(TABELA, self.s("S01"), valor=600000)
        self.assertEqual((r["faixa"], r["total"]), (3, 1500))
        self.assertIn("R$ 600.000,00", r["motivo_faixa"])

    def test_faixa_4_nao_muda(self):
        self.assertEqual(c.cotar(TABELA, self.s("S04"), paginas=200)["faixa"], 4)

    def test_urgencia_e_rodada(self):
        r = c.cotar(TABELA, self.s("S01"), urgencia=True, rodadas_extras=1)
        self.assertEqual(r["total"], 300 * 1.5 + 150)
        self.assertEqual(r["prazo_dias_uteis"], 1)

    def test_idioma_sem_acrescimo_na_tabela(self):
        self.assertEqual(c.cotar(TABELA, self.s("S01"), idioma_estrangeiro=True)["total"], 300)

    def test_idioma_com_acrescimo(self):
        t = json.loads(json.dumps(TABELA))
        t["acrescimos"]["idioma_estrangeiro_pct"] = 50
        r = c.cotar(t, c.achar_servico(t, "S02"), idioma_estrangeiro=True, urgencia=True)
        self.assertEqual(r["total"], 800 * 1.5 * 1.5)

    def test_sinonimo(self):
        self.assertEqual(self.s("quero revisar contrato de fornecedor")["id"], "S01")

    def test_servico_inexistente(self):
        with self.assertRaises(KeyError):
            self.s("inventário judicial")


class PropostaTest(unittest.TestCase):
    def test_gera_markdown_e_html(self):
        with tempfile.TemporaryDirectory() as d:
            saida = str(pathlib.Path(d) / "p")
            rc = c.main(["proposta", str(SKILL / "tabela-modelo.json"), "--servico", "S01", "--paginas", "20",
                         "--cliente", "Cliente Exemplo Ltda.", "--objeto", "Revisão do contrato de fornecimento",
                         "--data", "2026-12-14", "--numero", "PROP-2026-0007", "--saida", saida])
            self.assertEqual(rc, 0)
            texto = pathlib.Path(saida + ".md").read_text(encoding="utf-8")
            h = pathlib.Path(saida + ".html").read_text(encoding="utf-8")
        self.assertIn("PROPOSTA DE HONORÁRIOS Nº PROP-2026-0007", texto)
        self.assertIn("14/12/2026 · válida até 21/12/2026", texto)
        self.assertIn("R$ 1.500,00 (mil e quinhentos reais)", texto)
        self.assertIn("A faixa subiu de 1 para 3", texto)
        self.assertNotIn("{", texto)
        self.assertIn("<h1>PROPOSTA DE HONORÁRIOS", h)
        self.assertIn("<h2>3. HONORÁRIOS</h2>", h)


if __name__ == "__main__":
    unittest.main()
