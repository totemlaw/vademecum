"""Feriados estaduais fixos que fecham o fórum em toda a UF.

Regra usada para montar esta tabela (12/12/2026): só entra a data confirmada em calendário
oficial de tribunal ou em pelo menos três fontes independentes que concordam entre si
(Wikipédia "Feriados no Brasil" com o número da lei, biblioteca aberta python-holidays 0.110,
listas da Pontotel e da Genyo de 2026/2027). Quando as fontes divergem ou o estado transfere
a data por decreto, a data fica fora e vai para UFS_FORA ou para a nota da UF.

Por que deixar fora em caso de dúvida: um feriado a mais empurra o vencimento para depois e
pode fazer o advogado perder o prazo. Um feriado a menos adianta o vencimento, o que é seguro.

Fontes oficiais consultadas:
- TJGO, Calendário 2026 (tjgo.jus.br, arquivo "Calendario do TJGO_2026_publicado-2.pdf").
- TJCE, Portaria 2924/2025, feriados e pontos facultativos de 2026 (portal.tjce.jus.br).
- TJAC, Portaria PRESI 6569/2025, feriados de 2026 (tjac.jus.br).
- Justiça Federal no Amapá, Portaria SJAP-Diref 2/2025 (trf1.jus.br/sjap).
- Justiça Federal no Tocantins, Portaria SJTO-Diref 1/2025 (trf1.jus.br/sjto).
- TRT da 14ª Região, Portaria 1640/2025, calendário 2026 (Rondônia e Acre).
- STF, notícia "STF valida criação de feriado de Corpus Christi no Estado do Rio de Janeiro" (jun/2026).
"""

# UF -> lista de (mês, dia, nome, fonte, ano em que passou a valer ou None)
FERIADOS_ESTADUAIS: dict[str, list[tuple[int, int, str, str, int | None]]] = {
    "AL": [
        (6, 24, "São João", "Lei estadual 5.508/1993", None),
        (6, 29, "São Pedro", "Lei estadual 5.509/1993", None),
        (9, 16, "Emancipação Política de Alagoas", "Wikipédia, python-holidays, Pontotel e Genyo", None),
        (11, 30, "Dia do Evangélico", "Wikipédia, python-holidays, Pontotel e Genyo", 2013),
    ],
    "AM": [(9, 5, "Elevação do Amazonas à categoria de província", "Lei Promulgada estadual 25/1977", None)],
    "AP": [
        (3, 19, "São José", "Portaria SJAP-Diref 2/2025 (Justiça Federal no Amapá)", None),
        (5, 15, "Dia de Cabralzinho", "Portaria SJAP-Diref 2/2025 (Justiça Federal no Amapá)", None),
        (9, 13, "Criação do Território Federal do Amapá", "Portaria SJAP-Diref 2/2025 (Justiça Federal no Amapá)", None),
    ],
    "BA": [(7, 2, "Independência da Bahia", "Constituição da Bahia, art. 6º, §3º; Wikipédia, python-holidays, Pontotel e Genyo", None)],
    "CE": [(3, 25, "Data Magna do Ceará", "Emenda à Constituição estadual 73/2011; Portaria TJCE 2924/2025", None)],
    "DF": [(11, 30, "Dia do Evangélico", "Lei distrital 963/1995", None)],
    "GO": [
        (7, 26, "Fundação da Cidade de Goiás", "Calendário TJGO 2026 (art. 123 do Regimento Interno e art. 91 da Lei estadual 21.268/2022)", None),
        (10, 24, "Aniversário de Goiânia (feriado em todas as comarcas)", "Calendário TJGO 2026 (art. 123 do Regimento Interno e art. 91 da Lei estadual 21.268/2022)", None),
    ],
    "MA": [(7, 28, "Adesão do Maranhão à Independência", "Lei estadual 2.457/1964", None)],
    "MS": [(10, 11, "Criação do Estado de Mato Grosso do Sul", "Lei estadual 10/1979", None)],
    "PA": [(8, 15, "Adesão do Grão-Pará à Independência", "Lei estadual 5.999/1996", None)],
    "PB": [(8, 5, "Fundação do Estado da Paraíba", "Lei estadual 3.489/1967", None)],
    "PE": [(3, 6, "Revolução Pernambucana de 1817 (Data Magna)", "Lei estadual 13.386/2007, data fixa pela Lei 16.059/2017", 2018)],
    "PI": [(10, 19, "Dia do Piauí", "Wikipédia, python-holidays, Pontotel e Genyo", None)],
    "RJ": [(4, 23, "Dia de São Jorge", "Lei estadual 5.198/2008", 2008)],
    "RN": [(10, 3, "Mártires de Cunhaú e Uruaçu", "Lei estadual 8.913/2006", 2007)],
    "RO": [(1, 4, "Criação do Estado de Rondônia", "Lei estadual 2.291/2010; Portaria TRT-14 1640/2025", None)],
    "RR": [(10, 5, "Criação do Estado de Roraima", "Wikipédia, python-holidays, Pontotel e Genyo", None)],
    "RS": [(9, 20, "Revolução Farroupilha", "Decreto estadual 36.180/1995", None)],
    "SE": [(7, 8, "Emancipação Política de Sergipe", "Wikipédia, python-holidays, Pontotel e Genyo", None)],
    "SP": [(7, 9, "Revolução Constitucionalista de 1932", "Lei estadual 9.497/1997", 1997)],
    "TO": [
        (8, 15, "Dia do Senhor do Bonfim", "Lei estadual 4.509/2024; Portaria SJTO-Diref 1/2025", 2025),
        (9, 8, "Nossa Senhora da Natividade", "Lei estadual 627/1993", None),
        (10, 5, "Criação do Estado do Tocantins", "Lei estadual 98/1989", None),
    ],
    # UFs sem feriado estadual em dia útil além dos nacionais: a lista vazia é intencional.
    "MG": [],  # 21/4 (Data Magna) coincide com Tiradentes
    "MT": [],  # 20/11 virou feriado nacional (Lei 14.759/2023)
    "PR": [],  # 19/12 revogado pela Lei 18.384/2014; Nossa Senhora do Rocio cai em 15/11
    "SC": [],  # Data Magna (11/8) e Santa Catarina de Alexandria (25/11) passam para o domingo seguinte
    "ES": [],  # só o feriado móvel abaixo
}

# Feriados estaduais móveis: UF -> lista de (dias depois da Páscoa, nome, fonte, desde)
MOVEIS_ESTADUAIS: dict[str, list[tuple[int, str, str, int | None]]] = {
    "ES": [(8, "Nossa Senhora da Penha (segunda-feira, 8 dias após a Páscoa)", "Lei estadual 11.010/2019", 2020)],
}

# Já cobertos pelos dias sem expediente forense nacionais da calculadora, citados só para registro:
# RJ, terça-feira de Carnaval (Lei estadual 5.243/2008) e Corpus Christi (Lei estadual 11.002/2025,
# validada pelo STF em junho de 2026).

# UFs ou datas que ficaram fora por falta de confirmação ou porque a data muda por decreto.
UFS_FORA: dict[str, str] = {
    "AC": ("O Acre transfere feriados estaduais para outro dia da semana por lei (Lei estadual 2.126/2009); "
           "em 2026 o TJAC mudou 20/1 para 22/1 e 17/11 para 19/11. Como a data muda todo ano, os feriados "
           "do Acre não entram automaticamente: informe as datas da portaria do TJAC em feriados_extras."),
}

NOTAS_UF: dict[str, str] = {
    "AP": "25/7 (São Tiago) aparece em uma fonte só e ficou fora.",
    "CE": "19/3 (São José) é ponto facultativo no TJCE em 2026; se o tribunal fechar, informe em feriados_extras.",
    "GO": "28/10 (Dia do Servidor) é feriado no TJGO pela Lei 20.756/2020, mas costuma ser transferido: informe em feriados_extras.",
    "RN": "7/8 aparece em uma fonte só e pode ser municipal (Touros); ficou fora.",
    "RO": "18/6 (Dia do Evangélico, Lei 1.026/2001) é questionado no STF e não consta do calendário do TRT-14; ficou fora.",
    "TO": "18/3 (Autonomia) não foi confirmado em calendário oficial e ficou fora. O governo às vezes transfere 5/10 por decreto.",
}

UFS = {"AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT", "PA", "PB", "PE", "PI",
       "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO"}
