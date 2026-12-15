"""Testes da varredura. Rode com: python3 -m unittest discover -s tests"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "checar-publicidade-oab" / "scripts"))

from varrer_termos import varrer  # noqa: E402

# Exemplos fictícios. Nenhum nome ou número é real.
POST_RUIM = """
<html><body>
<h1>Somos o melhor escritório da cidade!</h1>
<p>Consulta grátis. Honorários a partir de R$ 500, parcele em 10x.</p>
<p>Garantimos sua indenização: ganhamos 98% das causas e conseguimos R$ 1,2 milhão para nossos clientes.</p>
<p>Não perca seu direito, entre na Justiça já. Especialista em tudo.</p>
<p>Escritório premiado, com selo OAB.</p>
</body></html>
"""

POST_BOM = """
Ana Exemplo Advocacia
Dra. Ana Exemplo, OAB/SP 000.001
Contratos e direito societário. Atendimento de segunda a sexta, das 9h às 18h.
O atendimento inicial é feito por um atendente virtual com inteligência artificial,
que avisa isso na primeira mensagem. A análise jurídica é sempre de um advogado.
"""


def codigos(resultado):
    return {a["codigo"] for a in resultado["achados"]}


class VarreduraTest(unittest.TestCase):
    def test_post_ruim_aponta_os_itens_esperados(self):
        r = varrer(POST_RUIM)
        self.assertTrue({"P04", "P05", "P06", "P07", "P08", "P10", "P13", "P14"} <= codigos(r))
        self.assertTrue(r["P01_falta_inscricao"])

    def test_post_bom_tem_inscricao_e_so_aviso_de_ia(self):
        r = varrer(POST_BOM)
        self.assertFalse(r["P01_falta_inscricao"])
        self.assertEqual(r["inscricao_oab_encontrada"], ["OAB/SP 000.001"])
        self.assertEqual(codigos(r), {"P22"})

    def test_numero_de_norma_nao_vira_superlativo(self):
        r = varrer("Instrução Normativa RFB nº 1.719/2017 e Lei nº 10.406/2002")
        self.assertNotIn("P05", codigos(r))

    def test_numero_um_como_superlativo(self):
        r = varrer("Somos o escritório nº 1 em direito digital")
        self.assertIn("P05", codigos(r))

    def test_inscricao_com_nome_extenso(self):
        r = varrer("Sociedade registrada na OAB/SP sob o nº 00.001")
        self.assertFalse(r["P01_falta_inscricao"])

    def test_html_ignora_script_e_estilo(self):
        r = varrer("<script>var x='o melhor';</script><style>.melhor{}</style><p>Texto sóbrio.</p>")
        self.assertEqual(r["achados"], [])

    def test_acento_e_caixa_nao_atrapalham(self):
        r = varrer("RESULTADO GARANTIDO e Líder de mercado")
        self.assertTrue({"P05", "P07"} <= codigos(r))


if __name__ == "__main__":
    unittest.main()
