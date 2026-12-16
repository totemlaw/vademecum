"""Testes do plugin. Rode com: python3 -m unittest discover -s tests"""
import json
import pathlib
import re
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parents[1]
SKILL = RAIZ / "skills" / "revisar-texto" / "SKILL.md"
sys.path.insert(0, str(SKILL.parent / "scripts"))

from conferir import conferir  # noqa: E402

TRAVESSOES = ("\u2014", "\u2013")
# Palavras que o texto da skill (instruções e respostas ao usuário) não usa.
VETADAS = [r"juízo", r"juizo", r"da casa", r"\bpedidos?\b"]


def arquivos_do_plugin():
    return [p for p in RAIZ.rglob("*") if p.is_file() and "__pycache__" not in p.parts]


def frontmatter(texto):
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.DOTALL)
    if not m:
        return {}
    campos = {}
    for linha in m.group(1).splitlines():
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            campos[chave.strip()] = valor.strip()
    return campos


class SkillTest(unittest.TestCase):
    def test_frontmatter_tem_name_e_description(self):
        campos = frontmatter(SKILL.read_text(encoding="utf-8"))
        self.assertEqual(campos.get("name"), "revisar-texto")
        self.assertGreater(len(campos.get("description", "")), 40)

    def test_plugin_json(self):
        dados = json.loads((RAIZ / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(dados["name"], "texto-sem-cara-de-ia")
        self.assertEqual(dados["license"], "Apache-2.0")
        self.assertEqual(dados["author"]["name"], "TOTEM")
        self.assertIn("utm_source=plugin", dados["homepage"])

    def test_nenhum_arquivo_tem_travessao(self):
        for arquivo in arquivos_do_plugin():
            texto = arquivo.read_text(encoding="utf-8")
            for t in TRAVESSOES:
                self.assertNotIn(t, texto, f"travessão em {arquivo.relative_to(RAIZ)}")

    def test_instrucoes_sem_palavras_vetadas(self):
        for arquivo in [SKILL, RAIZ / "README.md"]:
            texto = arquivo.read_text(encoding="utf-8").lower()
            for padrao in VETADAS:
                self.assertIsNone(re.search(padrao, texto), f"{padrao} em {arquivo.name}")


class ConferirTest(unittest.TestCase):
    ORIGINAL = (
        "Cumpre salientar que, nos autos nº 0000001-23.2026.8.26.0001, o valor de R$ 10.000,00 "
        "venceu em 05/01/2026, consoante o art. 397 do Código Civil."
    )

    def test_revisao_fiel_passa(self):
        revisado = (
            "Nos autos nº 0000001-23.2026.8.26.0001, o valor de R$ 10.000,00 venceu em "
            "05/01/2026, conforme o art. 397 do Código Civil."
        )
        r = conferir(self.ORIGINAL, revisado)
        self.assertTrue(r["ok"], r)

    def test_valor_trocado_e_expressao_que_ficou_falham(self):
        revisado = (
            "Cumpre salientar que, nos autos nº 0000001-23.2026.8.26.0001, o valor de R$ 1.000,00 "
            "venceu em 05/01/2026, conforme o art. 397 do Código Civil."
        )
        r = conferir(self.ORIGINAL, revisado)
        self.assertFalse(r["ok"])
        self.assertIn("R$ 10.000,00", r["sumiu"]["valor"])
        self.assertIn("R$ 1.000,00", r["apareceu"]["valor"])
        self.assertIn("cumpre salientar", r["proibidas"])

    def test_travessao_no_revisado_falha(self):
        revisado = "O valor de R$ 10.000,00 \u2014 vencido em 05/01/2026 \u2014 segue em aberto."
        r = conferir("O valor de R$ 10.000,00, vencido em 05/01/2026, segue em aberto.", revisado)
        self.assertEqual(r["travessoes"], 2)
        self.assertFalse(r["ok"])


if __name__ == "__main__":
    unittest.main()
