"""Rode com: python3 -m unittest discover -s tests"""
import json
import pathlib
import sys
import tempfile
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
SKILL = AQUI.parent / "skills" / "montar-contrato"
sys.path.insert(0, str(SKILL / "scripts"))

import contrato as c  # noqa: E402

MODELO = (SKILL / "contrato-modelo.md").read_text(encoding="utf-8")
DADOS = json.loads((SKILL / "dados-exemplo.json").read_text(encoding="utf-8"))


class MontagemTest(unittest.TestCase):
    def test_preenche_tudo(self):
        t = c.preencher(MODELO, DADOS)
        self.assertNotIn("{{", t)
        self.assertIn("R$ 1.200,00 (mil e duzentos reais)", t)
        self.assertIn("2 dias úteis", t)
        self.assertIn("6.4. Atendimento virtual.", t)

    def test_clausula_6_cobre_a_recomendacao_001_2024(self):
        t = c.preencher(MODELO, DADOS)
        for trecho in ("Para que serve", "Benefícios e limites", "Riscos e medidas de segurança",
                       "Revisão humana", "Recusa", "Não autorizo o uso de inteligência artificial"):
            self.assertIn(trecho, t)

    def test_sem_assistente_virtual_some_a_clausula(self):
        d = dict(DADOS, assistente_virtual=False)
        self.assertNotIn("Atendimento virtual", c.preencher(MODELO, d))

    def test_campo_faltando(self):
        d = {k: v for k, v in DADOS.items() if k != "foro"}
        with self.assertRaises(c.CampoFaltando) as e:
            c.preencher(MODELO, d)
        self.assertIn("foro", str(e.exception))


class AceiteTest(unittest.TestCase):
    def test_fluxo_completo_e_texto_alterado(self):
        with tempfile.TemporaryDirectory() as d:
            dados = pathlib.Path(d) / "dados.json"
            dados.write_text(json.dumps(DADOS), encoding="utf-8")
            saida = str(pathlib.Path(d) / "ct")
            reg = c.montar(str(dados), str(SKILL / "contrato-modelo.md"), saida)
            self.assertEqual(len(reg["sha256"]), 64)
            self.assertIn(reg["sha256"], pathlib.Path(saida + ".html").read_text(encoding="utf-8"))
            r = c.aceitar(saida + ".registro.json", "Cliente Exemplo", "sim", "nao_autorizo", "sim", "e-mail")
            self.assertEqual(r["aceite"]["ia"], "nao_autorizo")
            # texto mexido depois de gerado: aceite recusado
            p = pathlib.Path(saida + ".md")
            p.write_text(p.read_text(encoding="utf-8") + "x", encoding="utf-8")
            with self.assertRaises(ValueError):
                c.aceitar(saida + ".registro.json", "Cliente Exemplo", "sim", "autorizo", "sim", "e-mail")

    def test_sem_aceite_nao_registra(self):
        with tempfile.TemporaryDirectory() as d:
            dados = pathlib.Path(d) / "dados.json"
            dados.write_text(json.dumps(DADOS), encoding="utf-8")
            saida = str(pathlib.Path(d) / "ct")
            c.montar(str(dados), str(SKILL / "contrato-modelo.md"), saida)
            with self.assertRaises(ValueError):
                c.aceitar(saida + ".registro.json", "X", "nao", "autorizo", "sim", "e-mail")


if __name__ == "__main__":
    unittest.main()
