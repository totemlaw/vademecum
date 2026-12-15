"""Clientes das fontes públicas. Cada função devolve dados já resumidos e cita a fonte."""
import os
import re
from datetime import date

import httpx

UA = {"User-Agent": "totem-dados-abertos/0.1 (+https://github.com/totemlaw)"}
TIMEOUT = httpx.Timeout(30.0)


def _so_digitos(s: str) -> str:
    return re.sub(r"\D", "", s or "")


def cnpj_valido(cnpj: str) -> bool:
    c = _so_digitos(cnpj)
    if len(c) != 14 or c == c[0] * 14:
        return False
    def dv(base: str, pesos: list[int]) -> str:
        r = sum(int(x) * p for x, p in zip(base, pesos)) % 11
        return "0" if r < 2 else str(11 - r)
    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    d1 = dv(c[:12], p1)
    d2 = dv(c[:12] + d1, [6] + p1)
    return c[12:] == d1 + d2


async def _get(url: str, params: dict | None = None, headers: dict | None = None):
    async with httpx.AsyncClient(timeout=TIMEOUT, headers={**UA, **(headers or {})}) as cli:
        r = await cli.get(url, params=params)
        r.raise_for_status()
        return r.json()


# Banco Central, SGS (ODbL)
async def serie_sgs(codigo: int, inicio: date, fim: date) -> dict[date, float]:
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
    dados = await _get(url, {"formato": "json", "dataInicial": inicio.strftime("%d/%m/%Y"),
                             "dataFinal": fim.strftime("%d/%m/%Y")})
    out = {}
    for linha in dados:
        dd, mm, aa = linha["data"].split("/")
        out[date(int(aa), int(mm), 1)] = float(linha["valor"])
    return out


# CGU, Portal da Transparência: CEIS e CNEP (chave grátis)
async def sancoes(cnpj: str) -> dict:
    chave = os.environ.get("PORTAL_TRANSPARENCIA_CHAVE")
    if not chave:
        return {"erro": "Falta a chave grátis do Portal da Transparência. Cadastre em "
                        "portaldatransparencia.gov.br/api-de-dados/cadastrar-email e defina "
                        "PORTAL_TRANSPARENCIA_CHAVE."}
    c = _so_digitos(cnpj)
    base = "https://api.portaldatransparencia.gov.br/api-de-dados"
    h = {"chave-api-dados": chave, "Accept": "application/json"}
    out = {}
    for cadastro in ("ceis", "cnep"):
        itens = await _get(f"{base}/{cadastro}", {"codigoSancionado": c, "pagina": 1}, h)
        out[cadastro.upper()] = [
            {
                "sancao": (i.get("tipoSancao") or {}).get("descricaoResumida"),
                "orgao": (i.get("orgaoSancionador") or {}).get("nome"),
                "inicio": i.get("dataInicioSancao"),
                "fim": i.get("dataFimSancao"),
                "processo": i.get("numeroProcesso"),
                "fundamentacao": [f.get("descricao") for f in i.get("fundamentacao") or []],
            }
            for i in itens
        ]
    out["fonte"] = "CGU, Portal da Transparência (CEIS e CNEP)"
    return out


# PNCP
MODALIDADES = {"leilao_eletronico": 1, "dialogo_competitivo": 2, "concurso": 3, "concorrencia_eletronica": 4,
               "concorrencia_presencial": 5, "pregao_eletronico": 6, "pregao_presencial": 7,
               "dispensa": 8, "inexigibilidade": 9, "manifestacao_interesse": 10,
               "pre_qualificacao": 11, "credenciamento": 12, "leilao_presencial": 13}


async def licitacoes(data_inicial: date, data_final: date, modalidade: str, uf: str | None,
                     termo: str | None, pagina: int = 1) -> dict:
    params = {"dataInicial": data_inicial.strftime("%Y%m%d"), "dataFinal": data_final.strftime("%Y%m%d"),
              "codigoModalidadeContratacao": MODALIDADES[modalidade], "pagina": pagina, "tamanhoPagina": 50}
    if uf:
        params["uf"] = uf.upper()
    dados = await _get("https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao", params)
    itens = dados.get("data", []) if isinstance(dados, dict) else []
    if termo:
        t = termo.lower()
        itens = [i for i in itens if t in (i.get("objetoCompra") or "").lower()]
    return {
        "resultados": [
            {"orgao": (i.get("orgaoEntidade") or {}).get("razaoSocial"),
             "municipio": (i.get("unidadeOrgao") or {}).get("municipioNome"),
             "uf": (i.get("unidadeOrgao") or {}).get("ufSigla"),
             "objeto": i.get("objetoCompra"),
             "valor_estimado": i.get("valorTotalEstimado"),
             "publicacao": i.get("dataPublicacaoPncp"),
             "abertura_propostas": i.get("dataAberturaProposta"),
             "encerramento_propostas": i.get("dataEncerramentoProposta"),
             "numero_controle": i.get("numeroControlePNCP")}
            for i in itens
        ],
        "pagina": pagina,
        "total_paginas": dados.get("totalPaginas") if isinstance(dados, dict) else None,
        "fonte": "Portal Nacional de Contratações Públicas (PNCP)",
    }


# BrasilAPI, CNPJ (dados da Receita)
AVISO_RADAR = ("Consulta grátis mostra só a situação cadastral. Quadro societário, sócios, capital social "
               "e o restante da due diligence estão no TOTEM Radar.")


def resumo_cnpj(c: str, d: dict) -> dict:
    """Só a situação cadastral. De propósito, não devolve QSA, sócios nem capital social (TOTEM Radar)."""
    return {
        "cnpj": c,
        "razao_social": d.get("razao_social"),
        "nome_fantasia": d.get("nome_fantasia"),
        "situacao": d.get("descricao_situacao_cadastral"),
        "data_situacao": d.get("data_situacao_cadastral"),
        "cnae_principal": f"{d.get('cnae_fiscal')} {d.get('cnae_fiscal_descricao')}",
        "municipio": d.get("municipio"),
        "uf": d.get("uf"),
        "abertura": d.get("data_inicio_atividade"),
        "aviso": AVISO_RADAR,
        "fonte": "Receita Federal, via BrasilAPI",
    }


async def cnpj(cnpj: str) -> dict:
    c = _so_digitos(cnpj)
    d = await _get(f"https://brasilapi.com.br/api/cnpj/v1/{c}")
    return resumo_cnpj(c, d)


# Câmara dos Deputados
async def projetos_de_lei(palavras: str, ano: int | None, tipo: str = "PL") -> dict:
    params = {"keywords": palavras, "siglaTipo": tipo, "ordem": "DESC", "ordenarPor": "id", "itens": 20}
    if ano:
        params["ano"] = ano
    d = await _get("https://dadosabertos.camara.leg.br/api/v2/proposicoes", params,
                   {"Accept": "application/json"})
    return {
        "resultados": [{"projeto": f"{p['siglaTipo']} {p['numero']}/{p['ano']}", "ementa": p.get("ementa"),
                        "link": f"https://www.camara.leg.br/propostas-legislativas/{p['id']}"}
                       for p in d.get("dados", [])],
        "fonte": "Câmara dos Deputados, Dados Abertos",
    }


# Querido Diário (Open Knowledge Brasil)
async def diarios_municipais(termo: str, codigo_ibge: str | None, desde: str | None, ate: str | None) -> dict:
    params = {"querystring": termo, "size": 10, "sort_by": "descending_date"}
    if codigo_ibge:
        params["territory_ids"] = codigo_ibge
    if desde:
        params["published_since"] = desde
    if ate:
        params["published_until"] = ate
    d = await _get("https://api.queridodiario.ok.org.br/gazettes", params)
    return {
        "total": d.get("total_gazettes"),
        "resultados": [{"municipio": g.get("territory_name"), "uf": g.get("state_code"), "data": g.get("date"),
                        "trechos": (g.get("excerpts") or [])[:3], "link": g.get("url")}
                       for g in d.get("gazettes", [])],
        "fonte": "Querido Diário, Open Knowledge Brasil",
    }
