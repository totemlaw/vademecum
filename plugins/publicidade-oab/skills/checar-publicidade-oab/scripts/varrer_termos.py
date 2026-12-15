#!/usr/bin/env python3
"""Varredura de termos de risco em publicidade da advocacia.

Lê texto puro ou HTML (arquivo ou entrada padrão) e devolve, em JSON,
os trechos que pedem um olhar pelo checklist (checklist.md). A varredura
só aponta candidatos: quem decide se o item está ok, em atenção ou fora
é a leitura do texto inteiro.

Uso:
    python3 varrer_termos.py pagina.html
    cat post.txt | python3 varrer_termos.py -
"""
from __future__ import annotations

import html
import json
import re
import sys
import unicodedata

# (código do checklist, rótulo, padrões em texto normalizado sem acento)
REGRAS: list[tuple[str, str, list[str]]] = [
    ("P04", "Chamada para litigar ou contratar", [
        r"\bentre (ja )?na justica\b", r"\bcontrate (ja|agora|hoje)\b", r"\bnao perca (o )?seu direito\b",
        r"\bprocesse (ja|agora|hoje)?\b", r"\bfale (ja|agora) com\b",
    ]),
    ("P05", "Superlativo ou comparação", [
        r"\bo melhor\b", r"\ba melhor\b", r"\bos melhores\b", r"\bas melhores\b", r"\blider(es)?\b",
        r"\bnumero 1\b(?![.,]?\d)", r"\bn[oº]\.? ?1\b(?![.,]?\d)", r"\bmais experientes? (que|do que)\b", r"\bimbativel\b",
        r"\bincomparavel\b", r"\bmelhor (que|do que)\b", r"\btop ?\d+\b", r"\bunico escritorio\b",
    ]),
    ("P06", "Preço, desconto ou gratuidade", [
        r"\bgratis\b", r"\bgratuit[oa]s?\b", r"\bsem custo\b", r"\bdesconto\b", r"\bpromocao\b",
        r"\bconsulta (gratis|gratuita)\b", r"\br\$ ?\d", r"\ba partir de r\$", r"\bparcel(e|amos|ado) em\b",
        r"\bhonorarios?\b", r"\bso paga se ganhar\b",
    ]),
    ("P07", "Promessa de resultado", [
        r"\bgarant(imos|ia de|ido|ida)\b", r"\b100 ?% de (exito|sucesso|aprovacao)\b", r"\bganhe (sua|a) causa\b",
        r"\bresultado garantido\b", r"\bcausa ganha\b", r"\bsem risco\b",
    ]),
    ("P08", "Caso concreto, resultado ou cliente", [
        r"\bconseguimos\b", r"\bganhamos\b", r"\bvencemos\b", r"\bnossos clientes\b", r"\bclientes atendidos\b",
        r"\bcasos de sucesso\b", r"\bdepoimentos?\b", r"\bindenizacao de r\$\b", r"\brecuperamos\b",
        r"\bliminar (concedida|deferida)\b", r"\bsentenca favoravel\b", r"\bcases?\b",
    ]),
    ("P10", "Especialidade (exige título)", [
        r"\bespecialistas?\b", r"\bespecializad[oa]s?\b",
    ]),
    ("P12", "Estrutura do escritório ou ostentação", [
        r"\bmaior escritorio\b", r"\bestrutura completa\b", r"\bsede propria\b", r"\b\d+ advogados\b",
        r"\bescritorio de alto padrao\b", r"\bfiliais?\b",
    ]),
    ("P13", "Ranking ou prêmio", [
        r"\branking\b", r"\bpremiad[oa]s?\b", r"\bpremio\b", r"\banuario\b", r"\brecomendad[oa] por\b",
    ]),
    ("P14", "Símbolo da OAB", [
        r"\bselo (da )?oab\b", r"\baprovad[oa] pela oab\b", r"\bcertificad[oa] pela oab\b", r"\bparceir[oa] da oab\b",
    ]),
    ("P22", "Atendimento por robô ou IA", [
        r"\bchatbot\b", r"\brobo\b", r"\bassistente virtual\b", r"\batendente virtual\b",
        r"\binteligencia artificial\b", r"\b(?<![a-z])ia(?![a-z])\b",
    ]),
    ("P23", "Resposta jurídica automática a qualquer pessoa", [
        r"\btire suas duvidas (juridicas )?(gratis|na hora|24h)\b", r"\bconsulta juridica (online )?(gratis|gratuita|24h)\b",
        r"\bresposta juridica (imediata|na hora|automatica)\b",
    ]),
]

INSCRICAO = re.compile(r"\boab\s*/?\s*-?\s*[a-z]{2}\b[^\n]{0,20}?\d{1,3}(?:[.\s]?\d{3})+|\boab\s*n?[oº]?\.?\s*\d{3,}", re.I)


def normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return sem_acento.lower()


def texto_de_html(bruto: str) -> str:
    if "<" not in bruto or ">" not in bruto:
        return bruto
    t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", bruto)
    t = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h[1-6]|section|footer|header)>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()


def trecho(texto: str, ini: int, fim: int, folga: int = 60) -> str:
    a, b = max(0, ini - folga), min(len(texto), fim + folga)
    return re.sub(r"\s+", " ", texto[a:b]).strip()


def varrer(bruto: str) -> dict:
    texto = texto_de_html(bruto)
    norm = normalizar(texto)
    # normalizar remove só diacríticos e muda caixa; o tamanho se mantém para o alfabeto latino comum
    base = texto if len(norm) == len(texto) else norm
    achados = []
    for codigo, rotulo, padroes in REGRAS:
        vistos = set()
        for padrao in padroes:
            for m in re.finditer(padrao, norm):
                if m.start() in vistos:
                    continue
                vistos.add(m.start())
                achados.append({
                    "codigo": codigo,
                    "rotulo": rotulo,
                    "termo": base[m.start():m.end()],
                    "trecho": trecho(base, m.start(), m.end()),
                })
    inscricoes = sorted({re.sub(r"\s+", " ", m.group(0)).strip() for m in INSCRICAO.finditer(texto)})
    return {
        "caracteres": len(texto),
        "inscricao_oab_encontrada": inscricoes,
        "P01_falta_inscricao": not inscricoes,
        "achados": achados,
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    bruto = sys.stdin.read() if argv[1] == "-" else open(argv[1], encoding="utf-8", errors="replace").read()
    print(json.dumps(varrer(bruto), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
