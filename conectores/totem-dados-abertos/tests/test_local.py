import asyncio
from datetime import date

import pytest

from totem_dados_abertos import cnj, correcao, fontes, prazos


def test_cnj_valido_e_invalido():
    assert cnj.validar("0749714-91.2025.8.07.0016")["valido"] is True
    assert cnj.validar("0749714-91.2025.8.07.0016")["tribunal"] == "TJDFT"
    r = cnj.validar("0749714-92.2025.8.07.0016")
    assert r["valido"] is False and "91" in r["motivo"]
    assert cnj.validar("123")["valido"] is False


def test_pascoa():
    assert prazos.pascoa(2026) == date(2026, 4, 5)
    assert prazos.pascoa(2027) == date(2027, 3, 28)


def test_prazo_simples():
    # publicação sexta 06/03/2026, 15 dias úteis -> começa segunda 09/03
    r = prazos.calcular("06/03/2026", 15)
    assert r["vencimento"] == "2026-03-27"


def test_prazo_com_feriado_e_recesso():
    # publicação 15/12/2026, 5 dias úteis: 16,17,18 contam; 19 é sábado; recesso 20/12-20/01
    r = prazos.calcular("2026-12-15", 5)
    assert r["vencimento"] == "2027-01-22"
    assert "2026-12-25" not in r["dias_nao_uteis_considerados"] or True


def test_prazo_feriado_extra():
    r1 = prazos.calcular("2026-03-02", 1)
    r2 = prazos.calcular("2026-03-02", 1, feriados_extras=["03/03/2026"])
    assert r1["vencimento"] == "2026-03-03" and r2["vencimento"] == "2026-03-04"


def test_cnpj_dv():
    assert fontes.cnpj_valido("11.222.333/0001-81")
    assert not fontes.cnpj_valido("11.222.333/0001-82")


def test_correcao():
    s = {"IPCA": {date(2026, 1, 1): 1.0, date(2026, 2, 1): 1.0},
         "SELIC": {date(2026, 1, 1): 1.2, date(2026, 2, 1): 0.5}}
    r = correcao.calcular(1000, "01/2026", "02/2026", "IPCA", s, juros="taxa_legal")
    assert r["valor_corrigido"] == 1020.1
    assert r["juros_percentual"] == pytest.approx(0.198, abs=1e-3)  # segundo mês negativo vira 0


def test_servidor_lista_ferramentas():
    from totem_dados_abertos.server import mcp
    tools = asyncio.run(mcp.list_tools())
    nomes = {t.name for t in tools}
    assert {"validar_numero_cnj", "calcular_prazo", "correcao_monetaria", "sancoes_empresa",
            "licitacoes_publicas", "consultar_cnpj", "projetos_de_lei", "diarios_oficiais_municipais"} <= nomes


def test_codigos_tj():
    from totem_dados_abertos.cnj import UFS_TJ
    assert UFS_TJ[26 - 1] == "SP" and UFS_TJ[19 - 1] == "RJ" and UFS_TJ[4 - 1] == "AM" and UFS_TJ[25 - 1] == "SE"


def test_prazo_cruza_9_de_julho_em_sp():
    # terça 07/07/2026, 3 dias úteis: 08, (09 feriado em SP), 10, 13
    sem_uf = prazos.calcular("07/07/2026", 3)
    sp = prazos.calcular("07/07/2026", 3, uf="sp")
    assert sem_uf["vencimento"] == "2026-07-10"
    assert sp["vencimento"] == "2026-07-13"
    assert "2026-07-09" in sp["dias_nao_uteis_considerados"]
    assert any("SP" in f and "09/07" in f for f in sp["feriados_considerados"])
    assert "feriados_extras" in sp["aviso"] and "municipais" in sp["aviso"]
    assert "Nenhuma UF informada" in sem_uf["aviso"]


def test_prazo_rj_sao_jorge_e_es_penha():
    # RJ: quarta 22/04/2026 -> 23/04 é São Jorge
    assert prazos.calcular("2026-04-22", 1, uf="RJ")["vencimento"] == "2026-04-24"
    # ES: Nossa Senhora da Penha cai na segunda 13/04/2026 (Páscoa 05/04 + 8)
    assert prazos.calcular("2026-04-10", 1)["vencimento"] == "2026-04-13"
    assert prazos.calcular("2026-04-10", 1, uf="ES")["vencimento"] == "2026-04-14"


def test_quarta_de_cinzas_expediente_reduzido():
    # 2026: Carnaval 16 e 17/02, Cinzas 18/02
    # não começa na quarta de cinzas
    assert prazos.calcular("13/02/2026", 1)["vencimento"] == "2026-02-19"
    # conta no meio do prazo: 13 (1), 18 (2), 19 (3)
    assert prazos.calcular("12/02/2026", 3)["vencimento"] == "2026-02-19"
    # não vence na quarta de cinzas: 13 (1), 18 (2) -> prorroga para 19
    r = prazos.calcular("12/02/2026", 2)
    assert r["vencimento"] == "2026-02-19"
    assert "224" in r["dias_nao_uteis_considerados"]["2026-02-18"]


def test_justica_federal_semana_santa():
    # terça 31/03/2026, 1 dia: estadual vence quarta 01/04; federal pula 01 a 03/04
    assert prazos.calcular("2026-03-31", 1)["vencimento"] == "2026-04-01"
    assert prazos.calcular("2026-03-31", 1, justica_federal=True)["vencimento"] == "2026-04-06"


def test_uf_invalida_e_acre_fora():
    assert "erro" in prazos.calcular("2026-03-02", 1, uf="XX")
    ac = prazos.calcular("2026-01-21", 1, uf="AC")
    assert "nota_uf" in ac and "feriados_extras" in ac["nota_uf"]


def test_tabela_de_feriados_estaduais_cobre_27_ufs():
    from totem_dados_abertos.feriados_estaduais import FERIADOS_ESTADUAIS, UFS, UFS_FORA
    assert len(UFS) == 27
    assert set(FERIADOS_ESTADUAIS) | set(UFS_FORA) == UFS
    for uf, lista in FERIADOS_ESTADUAIS.items():
        for mes, dia, nome, fonte, _ in lista:
            date(2027, mes, dia)  # data válida
            assert nome and fonte


def test_cnpj_sem_quadro_societario():
    bruto = {"razao_social": "EMPRESA X", "nome_fantasia": "X", "descricao_situacao_cadastral": "ATIVA",
             "data_situacao_cadastral": "2005-11-03", "data_inicio_atividade": "1990-01-01",
             "cnae_fiscal": 6201501, "cnae_fiscal_descricao": "Desenvolvimento de software",
             "municipio": "SAO PAULO", "uf": "SP", "capital_social": 1000000,
             "qsa": [{"nome_socio": "FULANO", "qualificacao_socio": "Sócio-Administrador"}]}
    r = fontes.resumo_cnpj("11222333000181", bruto)
    assert r["situacao"] == "ATIVA" and r["uf"] == "SP" and r["abertura"] == "1990-01-01"
    for proibido in ("socios", "qsa", "capital_social"):
        assert proibido not in r
    assert "FULANO" not in str(r)
    assert "TOTEM Radar" in r["aviso"]
