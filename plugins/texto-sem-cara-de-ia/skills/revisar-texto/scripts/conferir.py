#!/usr/bin/env python3
"""Compara o texto original com o revisado.

Aponta dado técnico (processo, artigo, lei, valor, data, prazo, OAB, número solto)
que sumiu ou apareceu na revisão, e expressão que deveria ter saído e ficou.

Uso: python3 conferir.py original.txt revisado.txt
Saída: relatório em texto. Código de saída 0 se nada foi apontado, 1 se algo foi.
Sem dependências. Python 3.8 ou mais novo.
"""
import json
import re
import sys
import unicodedata
from collections import Counter

MESES = "janeiro|fevereiro|março|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro"

PADROES = {
    "processo": r"\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b",
    "artigo": r"\barts?\.\s*\d+[º°]?(?:[\s,]*(?:e|a)?\s*\d+[º°]?)*",
    "paragrafo": r"§\s*\d+[º°]?",
    "inciso": r"\binciso\s+[IVXLC]+\b",
    "lei": r"\b(?:Lei|Decreto|Medida Provisória)(?:\s+Complementar)?\s+n[º°o.]*\s*[\d.]+(?:/\d{2,4})?",
    "sumula": r"\bS[úu]mula\s+(?:Vinculante\s+)?(?:n[º°]\s*)?\d+",
    "valor": r"R\$\s*[\d.]+(?:,\d{2})?",
    "percentual": r"\b\d+(?:,\d+)?\s*%",
    "data": r"\b\d{1,2}/\d{1,2}/\d{2,4}\b|\b\d{1,2}º?\s+de\s+(?:" + MESES + r")\s+de\s+\d{4}\b",
    "prazo": r"\b\d+\s*(?:\([^)]{1,30}\)\s*)?dias(?:\s+úteis|\s+corridos)?",
    "oab": r"\bOAB/[A-Z]{2}\s*[\d.]+",
}

# Expressões que a skill manda tirar. Viram falha se ficarem no revisado.
PROIBIDAS = [
    "cumpre salientar", "cumpre destacar", "cumpre ressaltar", "cumpre registrar", "cumpre informar",
    "insta destacar", "insta salientar", "insta ressaltar",
    "vale ressaltar", "vale destacar", "vale salientar", "vale lembrar",
    "importante frisar", "importante destacar", "importante ressaltar",
    "nesse sentido", "neste sentido", "depreende-se",
    "consoante", "destarte", "dessarte", "outrossim", "hodiernamente",
    "mister se faz", "in casu", "de suma importancia",
]
# Expressões que podem ficar quando a praxe pede. Viram aviso, não falha.
AVISOS = ["data venia", "colend", "egregi", "nao apenas", "nao so"]
TRAVESSOES = ("\u2014", "\u2013")


def sem_acento(texto):
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def normalizar(item):
    return re.sub(r"\s+", " ", item.strip())


def extrair(texto):
    achados = {}
    for nome, padrao in PADROES.items():
        achados[nome] = Counter(normalizar(m.group(0)) for m in re.finditer(padrao, texto, re.IGNORECASE))
    achados["numeros"] = Counter(re.findall(r"\d+", texto))
    return achados


def comparar(original, revisado):
    a, b = extrair(original), extrair(revisado)
    resultado = {"sumiu": {}, "apareceu": {}, "repeticao_reduzida": {}}
    for nome in a:
        sumiu = sorted(set(a[nome]) - set(b[nome]))
        apareceu = sorted(set(b[nome]) - set(a[nome]))
        reduzida = sorted(k for k in a[nome] if k in b[nome] and b[nome][k] < a[nome][k])
        if sumiu:
            resultado["sumiu"][nome] = sumiu
        if apareceu:
            resultado["apareceu"][nome] = apareceu
        if reduzida and nome != "numeros":
            resultado["repeticao_reduzida"][nome] = reduzida
    return resultado


def varrer_expressoes(revisado):
    base = sem_acento(revisado)
    proibidas = [e for e in PROIBIDAS if re.search(r"\b" + re.escape(e) + r"\b", base)]
    avisos = [e for e in AVISOS if re.search(r"\b" + re.escape(e), base)]
    travessoes = sum(revisado.count(t) for t in TRAVESSOES)
    negrito = len(re.findall(r"\*\*[^*\n]+\*\*", revisado))
    return {"proibidas": proibidas, "avisos": avisos, "travessoes": travessoes, "negrito": negrito}


def conferir(original, revisado):
    r = comparar(original, revisado)
    r.update(varrer_expressoes(revisado))
    r["conferir_marcados"] = revisado.count("[conferir]")
    r["ok"] = not (r["sumiu"] or r["apareceu"] or r["proibidas"] or r["travessoes"])
    return r


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        original = f.read()
    with open(argv[2], encoding="utf-8") as f:
        revisado = f.read()
    r = conferir(original, revisado)
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
