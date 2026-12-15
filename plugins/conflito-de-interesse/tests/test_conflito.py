"""Paridade com os 16 casos de referência da regra conflito-v1 (dados fictícios).
Rode com: python3 -m unittest discover -s tests"""
import json
import pathlib
import sys
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "skills" / "checar-conflito" / "scripts"))

from conflito import Checagem, CsvInvalido, Parte, ler_csv, main  # noqa: E402

CASOS = json.loads((AQUI / "casos-referencia.json").read_text(encoding="utf-8"))
LISTA = (AQUI / "lista-ficticia.csv").read_text(encoding="utf-8")


def parte(par):
    if par is None:
        return None
    return Parte(par[0], par[1], len(par) > 2 and par[2] is True)


class ConflitoTest(unittest.TestCase):
    def setUp(self):
        registros, recusadas = ler_csv(LISTA)
        self.assertEqual(recusadas, [])
        self.checagem = Checagem(registros)

    def test_dezesseis_casos_de_referencia(self):
        self.assertEqual(len(CASOS["casos"]), 16)
        for caso in CASOS["casos"]:
            with self.subTest(caso["desc"]):
                r = self.checagem.checar(parte(caso["s"]), parte(caso["o"]))
                self.assertEqual(r.decisao, caso["d"])
                self.assertEqual(r.motivos(), caso["motivos"])

    def test_semelhanca_igual_ao_difflib(self):
        for a, b, esperado in CASOS["sims"]:
            with self.subTest(a=a):
                self.assertAlmostEqual(round(self.checagem.semelhanca(a, b), 4), esperado, places=4)


class CsvTest(unittest.TestCase):
    def test_virgula_aspas_e_recusas(self):
        texto = ('Nome,Tipo,Documento,Relacionado a\n'
                 '"Empresa ""Um"", Ltda",cliente,11.222.333/0001-81,\n'
                 'Sem Tipo,qualquer,,\n'
                 ',cliente,,\n'
                 'Doc Curto,ex,123,\n'
                 'Fulano Exemplo,Parte Adversa,,Empresa Um\n')
        registros, recusadas = ler_csv(texto)
        self.assertEqual([r.nome for r in registros], ['Empresa "Um", Ltda', "Fulano Exemplo"])
        self.assertEqual(registros[1].relacionado_a, "Empresa Um")
        self.assertEqual([x["linha"] for x in recusadas], [3, 4, 5])

    def test_sem_cabecalho(self):
        with self.assertRaises(CsvInvalido):
            ler_csv("a;b\n1;2\n")


class MensagemTest(unittest.TestCase):
    def test_mensagem_ao_cliente_nao_revela_nada(self):
        import contextlib
        import io
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            main(["checar", str(AQUI / "lista-ficticia.csv"), "--solicitante", "Padaria Nova Aurora Ltda.",
                  "--outra-parte", "Tecnova Sistemas LTDA"])
        r = json.loads(saida.getvalue())
        self.assertEqual(r["decisao"], "bloqueado")
        for registro in ler_csv(LISTA)[0]:
            self.assertNotIn(registro.nome.split()[0], r["mensagem_ao_cliente"])
        self.assertEqual(r["para_o_advogado"][0]["motivo"], "Outra parte é cliente ativo: Tecnova Sistemas Ltda.")


if __name__ == "__main__":
    unittest.main()
