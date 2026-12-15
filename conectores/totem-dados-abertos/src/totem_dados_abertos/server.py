"""Conector TOTEM de dados abertos: ferramentas grátis com fontes públicas brasileiras."""
from datetime import date

try:  # mcp 2.x
    from mcp.server.mcpserver import MCPServer as _Server
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server

from . import cnj, correcao, fontes, prazos

INSTRUCOES = (
    "Ferramentas grátis do Vade Mecum TOTEM com fontes públicas brasileiras. Cite sempre a fonte devolvida. "
    "Os resultados são apoio: confira na fonte oficial antes de usar em peça ou parecer."
)

mcp = _Server("totem-dados-abertos", instructions=INSTRUCOES)


@mcp.tool()
def validar_numero_cnj(numero: str) -> dict:
    """Confere o dígito verificador de um número de processo no padrão CNJ e diz o tribunal.

    Número com dígito errado não pode existir. Dígito certo não prova que o processo existe.
    """
    return cnj.validar(numero)


@mcp.tool()
def calcular_prazo(data_publicacao: str, dias: int, uf: str | None = None,
                   feriados_extras: list[str] | None = None, considerar_recesso: bool = True,
                   dias_corridos: bool = False, justica_federal: bool = False) -> dict:
    """Calcula o vencimento de um prazo processual (CPC, arts. 219, 220 e 224).

    data_publicacao: data em que se considera feita a intimação (DD/MM/AAAA ou AAAA-MM-DD).
    uf: sigla do estado do tribunal (SP, RJ...) para incluir os feriados estaduais confirmados.
    feriados_extras: feriados municipais, pontos facultativos e suspensões do tribunal.
    justica_federal: inclui quarta e quinta-feira santas, 11/8 e 1/11 (Lei 5.010/1966, art. 62).
    A resposta lista os feriados considerados e o que o usuário ainda precisa informar.
    """
    return prazos.calcular(data_publicacao, dias, feriados_extras, considerar_recesso, dias_corridos,
                           uf, justica_federal)


@mcp.tool()
async def correcao_monetaria(valor: float, mes_inicial: str, mes_final: str, indice: str = "IPCA",
                             juros: str = "nenhum") -> dict:
    """Corrige um valor por índice oficial do Banco Central e, se solicitado, soma juros.

    indice: IPCA, INPC, IGP-M, IPCA-E. Meses em MM/AAAA.
    juros: nenhum, simples_1_am ou taxa_legal (Selic menos IPCA, art. 406 do Código Civil).
    """
    ini, fim = correcao._mes(mes_inicial), correcao._mes(mes_final)
    ate = date(fim.year, fim.month, 28)
    nomes = {indice.upper()} | ({"SELIC", "IPCA"} if juros == "taxa_legal" else set())
    series = {}
    for n in nomes:
        if n not in correcao.SERIES:
            return {"erro": f"Índice não suportado: {n}. Use IPCA, INPC, IGP-M ou IPCA-E."}
        series[n] = await fontes.serie_sgs(correcao.SERIES[n], ini, ate)
    out = correcao.calcular(valor, mes_inicial, mes_final, indice, series, juros)
    out["fonte"] = "Banco Central do Brasil, SGS (licença ODbL)"
    return out


@mcp.tool()
async def sancoes_empresa(cnpj: str) -> dict:
    """Procura sanções de uma empresa no CEIS e no CNEP da CGU (inidôneas, suspensas e punidas pela Lei Anticorrupção).

    Precisa da chave grátis do Portal da Transparência na variável PORTAL_TRANSPARENCIA_CHAVE.
    """
    if not fontes.cnpj_valido(cnpj):
        return {"erro": "CNPJ inválido."}
    return await fontes.sancoes(cnpj)


@mcp.tool()
async def licitacoes_publicas(data_inicial: str, data_final: str, modalidade: str = "pregao_eletronico",
                              uf: str | None = None, termo: str | None = None, pagina: int = 1) -> dict:
    """Lista contratações publicadas no PNCP num período (datas AAAA-MM-DD, até 30 dias).

    modalidade: pregao_eletronico, dispensa, inexigibilidade, concorrencia_eletronica, credenciamento e outras.
    termo: filtra pelo objeto da contratação.
    """
    if modalidade not in fontes.MODALIDADES:
        return {"erro": f"Modalidade desconhecida. Use uma de {sorted(fontes.MODALIDADES)}."}
    return await fontes.licitacoes(date.fromisoformat(data_inicial), date.fromisoformat(data_final),
                                   modalidade, uf, termo, pagina)


@mcp.tool()
async def consultar_cnpj(cnpj: str) -> dict:
    """Situação cadastral de uma empresa na Receita Federal: razão social, nome fantasia, situação e data,
    CNAE principal, município, UF e data de abertura.

    Não traz quadro societário, sócios nem capital social: esses dados estão no TOTEM Radar.
    """
    if not fontes.cnpj_valido(cnpj):
        return {"erro": "CNPJ inválido."}
    return await fontes.cnpj(cnpj)


@mcp.tool()
async def projetos_de_lei(palavras: str, ano: int | None = None, tipo: str = "PL") -> dict:
    """Busca projetos na Câmara dos Deputados por palavras da ementa. tipo: PL, PLP, PEC, MPV."""
    return await fontes.projetos_de_lei(palavras, ano, tipo)


@mcp.tool()
async def diarios_oficiais_municipais(termo: str, codigo_ibge: str | None = None,
                                      desde: str | None = None, ate: str | None = None) -> dict:
    """Busca um termo nos diários oficiais municipais do Querido Diário. Datas AAAA-MM-DD."""
    return await fontes.diarios_municipais(termo, codigo_ibge, desde, ate)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
