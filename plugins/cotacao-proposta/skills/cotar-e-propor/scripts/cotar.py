#!/usr/bin/env python3
"""Cotação por tabela e proposta de honorários.

O escritório mantém a própria tabela (tabela-modelo.json como ponto de partida).
O script calcula o valor pela faixa do serviço e pelo porte do documento, aplica
urgência e idioma estrangeiro quando a tabela prevê, e monta a proposta em
Markdown e HTML (o HTML imprime direto em PDF).

Uso:
    python3 cotar.py servicos tabela.json
    python3 cotar.py cotar tabela.json --servico S01 [--paginas 20] [--valor 120000]
                     [--urgencia] [--idioma-estrangeiro] [--rodadas-extras 1]
    python3 cotar.py proposta tabela.json --servico S01 --cliente "Nome" --objeto "Revisão do contrato X"
                     [--numero PROP-2026-0001] [--forma a_vista|dividido|parcelado] [--parcelas 3]
                     [--data 2026-12-14] [--saida proposta]  (gera proposta.md e proposta.html)
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import sys
import unicodedata

# ---------- valores ----------


def fmt_valor(v: float) -> str:
    inteiro, cent = divmod(round(v * 100), 100)
    return f"{inteiro:,}".replace(",", ".") + f",{cent:02d}"


_UNID = ["", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze",
         "treze", "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
_DEZ = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
_CEM = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos",
        "oitocentos", "novecentos"]


def _ate_mil(n: int) -> str:
    if n == 100:
        return "cem"
    c, r = divmod(n, 100)
    partes = []
    if c:
        partes.append(_CEM[c])
    if r:
        if r < 20:
            partes.append(_UNID[r])
        else:
            d, u = divmod(r, 10)
            partes.append(_DEZ[d] + (f" e {_UNID[u]}" if u else ""))
    return " e ".join(partes)


def _inteiro_extenso(n: int) -> str:
    if n == 0:
        return "zero"
    milhoes, resto = divmod(n, 1_000_000)
    milhares, unidades = divmod(resto, 1000)
    grupos = []
    if milhoes:
        grupos.append((_ate_mil(milhoes) + (" milhão" if milhoes == 1 else " milhões"), milhoes))
    if milhares:
        grupos.append(("mil" if milhares == 1 else _ate_mil(milhares) + " mil", milhares))
    if unidades:
        grupos.append((_ate_mil(unidades), unidades))
    texto = grupos[0][0]
    for t, valor in grupos[1:]:
        # "mil e quinhentos", "dois mil e cem", mas "mil novecentos e noventa"
        texto += (" e " if valor < 100 or valor % 100 == 0 else " ") + t
    return texto


def valor_extenso(v: float) -> str:
    reais, cent = divmod(round(v * 100), 100)
    partes = []
    if reais:
        sufixo = "real" if reais == 1 else "reais"
        if reais % 1_000_000 == 0:
            sufixo = "de reais"
        partes.append(f"{_inteiro_extenso(reais)} {sufixo}")
    if cent:
        partes.append(f"{_inteiro_extenso(cent)} {'centavo' if cent == 1 else 'centavos'}")
    return " e ".join(partes) or "zero real"


# ---------- tabela ----------


def _sem_acento(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c)).lower()


def achar_servico(tabela: dict, chave: str) -> dict:
    k = _sem_acento(chave.strip())
    for s in tabela["servicos"]:
        if _sem_acento(s["id"]) == k or _sem_acento(s["servico"]) == k:
            return s
    for s in tabela["servicos"]:
        if any(_sem_acento(x) in k or k in _sem_acento(x) for x in s.get("sinonimos", [])):
            return s
    raise KeyError(f"Serviço não encontrado na tabela: {chave}")


def faixa_pelo_porte(tabela: dict, faixa_servico: int, paginas: int | None, valor: float | None) -> int:
    if faixa_servico >= 4:
        return faixa_servico
    porte = 1
    pmax, vmax = tabela["porte"]["paginas_max"], tabela["porte"]["valor_max"]
    if paginas is not None:
        porte = 3 if paginas > pmax["2"] else 2 if paginas > pmax["1"] else 1
    if valor is not None:
        porte = max(porte, 3 if valor > vmax["2"] else 2 if valor > vmax["1"] else 1)
    return max(faixa_servico, porte)


def cotar(tabela: dict, servico: dict, paginas=None, valor=None, urgencia=False, idioma_estrangeiro=False,
          rodadas_extras=0) -> dict:
    faixa = faixa_pelo_porte(tabela, int(servico["faixa"]), paginas, valor)
    dados_faixa = tabela["faixas"][str(faixa)]
    base = float(dados_faixa[servico["tipo_preco"]])
    linhas = [{"descricao": f"{servico['servico']}, faixa {faixa} ({dados_faixa['nome']})", "valor": base}]
    total = base
    acr = tabela.get("acrescimos", {})
    if idioma_estrangeiro and acr.get("idioma_estrangeiro_pct"):
        v = base * acr["idioma_estrangeiro_pct"] / 100
        linhas.append({"descricao": f"Documento em idioma estrangeiro (+{acr['idioma_estrangeiro_pct']}%)", "valor": v})
        total += v
    if urgencia:
        pct = acr.get("urgencia_pct")
        if pct is None:
            raise ValueError("A tabela não tem acréscimo de urgência.")
        v = total * pct / 100
        linhas.append({"descricao": f"Urgência (+{pct}%)", "valor": v})
        total += v
    if rodadas_extras:
        v = rodadas_extras * float(dados_faixa["rodada_extra"])
        linhas.append({"descricao": f"{rodadas_extras} rodada(s) extra(s)", "valor": v})
        total += v
    prazo = servico.get("prazo_urgente_dias_uteis") if urgencia else None
    prazo = prazo or servico["prazo_dias_uteis"]
    motivo_faixa = None
    if faixa > int(servico["faixa"]):
        motivo_faixa = (f"A faixa subiu de {servico['faixa']} para {faixa} pelo porte do documento"
                        f"{f', {paginas} páginas' if paginas is not None else ''}"
                        f"{f', R$ {fmt_valor(valor)} envolvidos' if valor is not None else ''}.")
    return {
        "servico": servico["id"],
        "faixa": faixa,
        "motivo_faixa": motivo_faixa,
        "linhas": linhas,
        "total": round(total, 2),
        "total_texto": f"R$ {fmt_valor(total)} ({valor_extenso(total)})",
        "prazo_dias_uteis": prazo,
        "rodadas_incluidas": servico.get("rodadas_ajuste", 0),
        "valor_rodada_extra": float(dados_faixa["rodada_extra"]),
    }


# ---------- proposta ----------

MODELO = """PROPOSTA DE HONORÁRIOS Nº {numero}
{data_emissao} · válida até {data_validade}
Para: {cliente}
De: {escritorio}

1. O QUE VAMOS FAZER
{objeto}.
{observacao_faixa}
Inclui:
{incluidos}
{linha_rodadas}

Não inclui:
{excluidos}

Solicitações fora desta lista recebem nova proposta antes de começarmos.

2. PRAZO
{prazo}, contados a partir do pagamento e do recebimento destes documentos:
{documentos}

3. HONORÁRIOS
{total_texto}, valor fechado para o escopo acima.
{detalhe}
Pagamento: {forma}.

O valor já inclui os tributos sobre os honorários. Custas, taxas, emolumentos e despesas de cartório ou registro não estão incluídos.

4. CONDIÇÕES
- Começamos depois do aceite, do pagamento (ou da primeira parcela) e do envio dos documentos.
- Pagamento em atraso tem multa de {multa}% e juros de {juros}% ao mês. Com mais de {pausa} dias de atraso, o trabalho fica pausado até a regularização.
- Nos comprometemos a executar o escopo com técnica e no prazo. O resultado final depende de terceiros e não pode ser garantido.
- Esta proposta não é parecer nem orientação jurídica sobre o seu caso. A análise começa depois da contratação.
- Usamos ferramentas de inteligência artificial como apoio. Todo trabalho entregue é revisado pelo advogado responsável, que responde tecnicamente por ele.
- Seus dados e documentos ficam sob sigilo profissional e são tratados só para este trabalho, conforme a LGPD e a nossa Política de Privacidade: {privacidade}.
- Atendimento, avisos e entregas {canal}.

5. COMO CONTRATAR
Responda dizendo que quer seguir. Em seguida enviamos o contrato para aceite e, depois dele, as instruções de pagamento.

{escritorio} · CNPJ {cnpj} · Registro {registro}
{advogado}
"""


def montar_proposta(tabela, servico, cot, cliente, objeto, numero, forma="a_vista", parcelas=None, data=None) -> str:
    e, p = tabela["escritorio"], tabela["proposta"]
    data = data or dt.date.today()
    validade = data + dt.timedelta(days=int(p["validade_dias"]))
    forma_txt = tabela["formas_pagamento"][forma].replace("{parcelas}", str(parcelas or ""))
    rodadas = cot["rodadas_incluidas"]
    linha_rodadas = ""
    if rodadas:
        txt = "1 rodada de ajuste incluída" if rodadas == 1 else f"Até {rodadas} rodadas de ajuste incluídas"
        linha_rodadas = f"- {txt}. A partir da seguinte, cada rodada custa R$ {fmt_valor(cot['valor_rodada_extra'])}."
    detalhe = ""
    if len(cot["linhas"]) > 1:
        detalhe = "\n".join(f"- {l['descricao']}: R$ {fmt_valor(l['valor'])}" for l in cot["linhas"]) + "\n"
    return MODELO.format(
        numero=numero, data_emissao=data.strftime("%d/%m/%Y"), data_validade=validade.strftime("%d/%m/%Y"),
        cliente=cliente, escritorio=e["nome"], objeto=objeto.rstrip("."),
        observacao_faixa=(cot["motivo_faixa"] + "\n") if cot["motivo_faixa"] else "",
        incluidos="\n".join(f"- {i}" for i in servico.get("itens_incluidos", [])),
        excluidos="\n".join(f"- {i}" for i in servico.get("itens_excluidos", [])),
        linha_rodadas=linha_rodadas,
        prazo="1 dia útil" if cot["prazo_dias_uteis"] == 1 else f"{cot['prazo_dias_uteis']} dias úteis",
        documentos="\n".join(f"- {d}" for d in servico.get("documentos_necessarios", [])),
        total_texto=cot["total_texto"], detalhe=detalhe, forma=forma_txt,
        multa=p["multa_atraso_pct"], juros=p["juros_atraso_mes_pct"], pausa=p["dias_pausa_atraso"],
        privacidade=e["politica_privacidade"], canal=e["canal"], cnpj=e["cnpj"], registro=e["registro_oab"],
        advogado=e["advogado_responsavel"],
    ).replace("\n\n\n", "\n\n")


def para_html(texto: str) -> str:
    corpo = []
    lista = False
    for linha in texto.splitlines():
        if linha.startswith("- "):
            if not lista:
                corpo.append("<ul>")
                lista = True
            corpo.append(f"<li>{html.escape(linha[2:])}</li>")
            continue
        if lista:
            corpo.append("</ul>")
            lista = False
        if not linha.strip():
            continue
        if linha[:2] in {f"{n}." for n in range(1, 10)} and linha.isupper():
            corpo.append(f"<h2>{html.escape(linha)}</h2>")
        elif linha.startswith("PROPOSTA DE HONORÁRIOS"):
            corpo.append(f"<h1>{html.escape(linha)}</h1>")
        else:
            corpo.append(f"<p>{html.escape(linha)}</p>")
    if lista:
        corpo.append("</ul>")
    estilo = ("body{font-family:Georgia,serif;max-width:720px;margin:40px auto;line-height:1.5;color:#111}"
              "h1{font-size:20px}h2{font-size:15px;margin-top:24px}@media print{body{margin:0}}")
    return (f"<!DOCTYPE html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\"><title>Proposta</title>"
            f"<style>{estilo}</style></head><body>{''.join(corpo)}</body></html>")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Cotação por tabela e proposta de honorários.")
    sub = ap.add_subparsers(dest="comando", required=True)
    s = sub.add_parser("servicos")
    s.add_argument("tabela")
    for nome in ("cotar", "proposta"):
        c = sub.add_parser(nome)
        c.add_argument("tabela")
        c.add_argument("--servico", required=True)
        c.add_argument("--paginas", type=int)
        c.add_argument("--valor", type=float, help="valor envolvido no documento, em reais")
        c.add_argument("--urgencia", action="store_true")
        c.add_argument("--idioma-estrangeiro", action="store_true")
        c.add_argument("--rodadas-extras", type=int, default=0)
        if nome == "proposta":
            c.add_argument("--cliente", required=True)
            c.add_argument("--objeto", required=True)
            c.add_argument("--numero")
            c.add_argument("--forma", default="a_vista")
            c.add_argument("--parcelas", type=int)
            c.add_argument("--data", type=dt.date.fromisoformat)
            c.add_argument("--saida", default="proposta")
    a = ap.parse_args(argv)
    with open(a.tabela, encoding="utf-8") as f:
        tabela = json.load(f)

    if a.comando == "servicos":
        for sv in tabela["servicos"]:
            print(f"{sv['id']}  {sv['servico']}  (faixa {sv['faixa']}, {sv['tipo_preco']})")
        if tabela.get("sob_consulta"):
            print("Sob consulta: " + ", ".join(tabela["sob_consulta"]))
        return 0

    try:
        servico = achar_servico(tabela, a.servico)
        cot = cotar(tabela, servico, a.paginas, a.valor, a.urgencia, a.idioma_estrangeiro, a.rodadas_extras)
    except (KeyError, ValueError) as erro:
        print(json.dumps({"erro": str(erro).strip("'\"")}, ensure_ascii=False))
        return 1

    if a.comando == "cotar":
        print(json.dumps(cot, ensure_ascii=False, indent=2))
        return 0

    data = a.data or dt.date.today()
    numero = a.numero or f"{tabela['proposta']['prefixo_numero']}-{data.year}-0001"
    texto = montar_proposta(tabela, servico, cot, a.cliente, a.objeto, numero, a.forma, a.parcelas, data)
    with open(a.saida + ".md", "w", encoding="utf-8") as f:
        f.write(texto)
    with open(a.saida + ".html", "w", encoding="utf-8") as f:
        f.write(para_html(texto))
    print(json.dumps({"numero": numero, "total": cot["total"], "arquivos": [a.saida + ".md", a.saida + ".html"]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
