#!/usr/bin/env python3
"""Contrato de honorários com cláusula de uso de IA e registro do aceite.

Uso:
    python3 contrato.py montar dados.json [--modelo ../contrato-modelo.md] [--saida contrato]
        Gera contrato.md, contrato.html e contrato.registro.json (com o SHA-256 do texto).

    python3 contrato.py aceite contrato.registro.json --nome "Nome" --le-e-aceita sim
                       --ia autorizo|nao_autorizo --dados sim --meio "resposta por e-mail de 14/12/2026"
        Confere se o contrato.md ainda tem o mesmo SHA-256 e grava o aceite no registro.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import pathlib
import re
import sys

AQUI = pathlib.Path(__file__).resolve().parent
MODELO_PADRAO = AQUI.parent / "contrato-modelo.md"
VERSAO_MODELO = "contrato-honorarios-ia-v0.1"

CLAUSULA_ASSISTENTE = ("6.4. Atendimento virtual. O primeiro atendimento pode ser feito por um assistente virtual, "
                       "que se apresenta como tal, não dá orientação jurídica e não decide nada pelo advogado. "
                       "O CONTRATANTE pode pedir para falar com uma pessoa da equipe a qualquer momento.")

# ---------- valor por extenso ----------
_U = ["", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze", "treze",
      "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
_D = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
_C = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos",
      "novecentos"]


def _ate_mil(n):
    if n == 100:
        return "cem"
    c, r = divmod(n, 100)
    p = [_C[c]] if c else []
    if r:
        p.append(_U[r] if r < 20 else _D[r // 10] + (f" e {_U[r % 10]}" if r % 10 else ""))
    return " e ".join(p)


def _extenso(n):
    mi, resto = divmod(n, 1_000_000)
    mil, un = divmod(resto, 1000)
    g = []
    if mi:
        g.append((_ate_mil(mi) + (" milhão" if mi == 1 else " milhões"), mi))
    if mil:
        g.append(("mil" if mil == 1 else _ate_mil(mil) + " mil", mil))
    if un:
        g.append((_ate_mil(un), un))
    t = g[0][0]
    for texto, v in g[1:]:
        t += (" e " if v < 100 or v % 100 == 0 else " ") + texto
    return t


def valor_texto(v: float) -> str:
    reais, cent = divmod(round(v * 100), 100)
    num = f"{reais:,}".replace(",", ".") + f",{cent:02d}"
    partes = []
    if reais:
        partes.append(f"{_extenso(reais)} {'real' if reais == 1 else 'de reais' if reais % 1_000_000 == 0 else 'reais'}")
    if cent:
        partes.append(f"{_extenso(cent)} {'centavo' if cent == 1 else 'centavos'}")
    return f"R$ {num} ({' e '.join(partes)})"


# ---------- montagem ----------


class CampoFaltando(Exception):
    pass


def preencher(modelo: str, dados: dict) -> str:
    campos = {k: v for k, v in dados.items() if not k.startswith("_")}
    if "valor" in campos and "valor_texto" not in campos:
        campos["valor_texto"] = valor_texto(float(campos["valor"]))
    if "prazo_dias_uteis" in campos and "prazo_texto" not in campos:
        n = int(campos["prazo_dias_uteis"])
        campos["prazo_texto"] = "1 dia útil" if n == 1 else f"{n} dias úteis"
    campos["clausula_assistente_virtual"] = CLAUSULA_ASSISTENTE if campos.get("assistente_virtual") else ""

    linhas = []
    for linha in modelo.splitlines():
        opcional = re.fullmatch(r"\{\{\?(\w+)\}\}", linha.strip())
        if opcional:
            if campos.get(opcional.group(1)):
                linhas.append(str(campos[opcional.group(1)]))
            continue
        linhas.append(linha)
    texto = "\n".join(linhas) + "\n"

    faltando = sorted({m for m in re.findall(r"\{\{(\w+)\}\}", texto) if campos.get(m) in (None, "")})
    if faltando:
        raise CampoFaltando("Faltam estes campos em dados.json: " + ", ".join(faltando))
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(campos[m.group(1)]), texto)


def sha256(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def para_html(texto: str, codigo: str) -> str:
    partes = []
    for linha in texto.splitlines():
        if not linha.strip():
            continue
        e = html.escape(linha)
        if linha.startswith("CONTRATO DE PRESTAÇÃO"):
            partes.append(f"<h1>{e}</h1>")
        elif re.match(r"^\d+\. [A-ZÁÉÍÓÚÂÊÔÃÕÇ ]+$", linha) or linha == "CONFIRMAÇÕES DO CONTRATANTE":
            partes.append(f"<h2>{e}</h2>")
        elif linha.startswith("[ ] "):
            partes.append(f"<p class=\"caixa\">&#9744; {html.escape(linha[4:])}</p>")
        else:
            partes.append(f"<p>{e}</p>")
    estilo = ("body{font-family:Georgia,serif;max-width:760px;margin:40px auto;line-height:1.5;color:#111}"
              "h1{font-size:19px}h2{font-size:15px;margin-top:22px}.caixa{margin-left:8px}"
              "footer{margin-top:32px;font-size:12px;color:#444;word-break:break-all}")
    return (f"<!DOCTYPE html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\"><title>Contrato</title>"
            f"<style>{estilo}</style></head><body>{''.join(partes)}"
            f"<footer>Código de verificação (SHA-256) do texto: {codigo}</footer></body></html>")


def montar(dados_path: str, modelo_path: str, saida: str) -> dict:
    dados = json.loads(pathlib.Path(dados_path).read_text(encoding="utf-8"))
    texto = preencher(pathlib.Path(modelo_path).read_text(encoding="utf-8"), dados)
    codigo = sha256(texto)
    pathlib.Path(saida + ".md").write_text(texto, encoding="utf-8")
    pathlib.Path(saida + ".html").write_text(para_html(texto, codigo), encoding="utf-8")
    registro = {
        "contrato": dados.get("numero_contrato"),
        "proposta": dados.get("numero_proposta"),
        "versao_modelo": VERSAO_MODELO,
        "arquivo": pathlib.Path(saida + ".md").name,
        "sha256": codigo,
        "gerado_em": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "aceite": None,
    }
    pathlib.Path(saida + ".registro.json").write_text(json.dumps(registro, ensure_ascii=False, indent=2),
                                                      encoding="utf-8")
    return registro


def aceitar(registro_path: str, nome: str, le_e_aceita: str, ia: str, dados: str, meio: str) -> dict:
    caminho = pathlib.Path(registro_path)
    registro = json.loads(caminho.read_text(encoding="utf-8"))
    contrato = caminho.parent / registro["arquivo"]
    atual = sha256(contrato.read_text(encoding="utf-8"))
    if atual != registro["sha256"]:
        raise ValueError("O texto do contrato mudou depois de gerado. Gere de novo antes de registrar o aceite.")
    if le_e_aceita != "sim" or dados != "sim":
        raise ValueError("Sem a confirmação de leitura e aceite e a de ciência sobre dados, não há aceite.")
    if ia not in ("autorizo", "nao_autorizo"):
        raise ValueError("A resposta sobre IA precisa ser autorizo ou nao_autorizo.")
    registro["aceite"] = {
        "nome": nome,
        "le_e_aceita": True,
        "ia": ia,
        "ciencia_dados": True,
        "meio": meio,
        "registrado_em": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "sha256_conferido": atual,
    }
    caminho.write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")
    return registro


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Contrato de honorários com cláusula de IA.")
    sub = ap.add_subparsers(dest="comando", required=True)
    m = sub.add_parser("montar")
    m.add_argument("dados")
    m.add_argument("--modelo", default=str(MODELO_PADRAO))
    m.add_argument("--saida", default="contrato")
    a_ = sub.add_parser("aceite")
    a_.add_argument("registro")
    a_.add_argument("--nome", required=True)
    a_.add_argument("--le-e-aceita", required=True, choices=["sim", "nao"])
    a_.add_argument("--ia", required=True, choices=["autorizo", "nao_autorizo"])
    a_.add_argument("--dados", required=True, choices=["sim", "nao"])
    a_.add_argument("--meio", required=True)
    a = ap.parse_args(argv)
    try:
        if a.comando == "montar":
            r = montar(a.dados, a.modelo, a.saida)
        else:
            r = aceitar(a.registro, a.nome, a.le_e_aceita, a.ia, a.dados, a.meio)
    except (CampoFaltando, ValueError) as erro:
        print(json.dumps({"erro": str(erro)}, ensure_ascii=False))
        return 1
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
