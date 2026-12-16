import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "montar-timesheet", "scripts"))
import conferir  # noqa: E402


def linha(**k):
    base = {"data": "2026-12-15", "cliente": "Cliente A", "caso": "Caso 1", "atividade": "Reunião",
            "inicio": "10:00", "fim": "11:00", "duracao": "01:00", "faturavel": "sim",
            "fonte": "agenda", "status": "confirmado", "observacao": ""}
    base.update(k)
    return base


class TestConferir(unittest.TestCase):
    def test_soma_por_caso(self):
        p, ac, por, tot = conferir.conferir([linha(), linha(inicio="14:00", fim="14:30", duracao="00:30")])
        self.assertEqual(p, [])
        self.assertEqual(tot, 90)
        self.assertEqual(por[("Cliente A", "Caso 1")], 90)

    def test_duracao_nao_bate(self):
        p, *_ = conferir.conferir([linha(duracao="02:00")])
        self.assertTrue(any("não bate" in x for x in p))

    def test_a_confirmar_sem_duracao(self):
        p, ac, por, tot = conferir.conferir([linha(inicio="", fim="", duracao="", status="a confirmar",
                                                   fonte="e-mail", observacao="tempo não informado")])
        self.assertEqual(p, [])
        self.assertEqual(len(ac), 1)
        self.assertEqual(tot, 0)

    def test_confirmado_sem_duracao_e_problema(self):
        p, *_ = conferir.conferir([linha(inicio="", fim="", duracao="")])
        self.assertTrue(any("precisa de cliente e duração" in x for x in p))

    def test_modelo(self):
        caminho = os.path.join(os.path.dirname(__file__), "..", "skills", "montar-timesheet", "modelo-timesheet.csv")
        linhas, faltam = conferir.ler(caminho)
        self.assertEqual(faltam, [])
        p, *_ = conferir.conferir(linhas)
        self.assertEqual(p, [])


if __name__ == "__main__":
    unittest.main()
