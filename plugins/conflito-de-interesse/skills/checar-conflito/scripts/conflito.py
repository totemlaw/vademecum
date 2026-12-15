#!/usr/bin/env python3
"""Checagem preliminar de conflito de interesses contra a lista do próprio escritório.

A lista fica no computador do escritório (CSV) e não sai dele. O script compara
o solicitante e a outra parte com a lista e devolve a decisão:

- bloqueado: a outra parte é cliente ativo, ou do mesmo grupo (CNPJ raiz);
- analise: ex-cliente, solicitante que já foi parte contrária, nome parecido
  sem documento para confirmar, ou pessoa física com o mesmo nome de cliente
  sem CPF;
- liberado: nenhuma coincidência, ou homônimo com CPF diferente.

Uso:
    python3 conflito.py validar lista.csv
    python3 conflito.py checar lista.csv --solicitante "Nome" [--doc-solicitante 000]
                                         [--outra-parte "Nome"] [--doc-outra-parte 000]

Saída em JSON. O campo "mensagem_ao_cliente" é o único que pode ir para o
cliente: ele não diz nada sobre a outra parte nem sobre a lista.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field, asdict
from difflib import SequenceMatcher

REGRA_VERSAO = "conflito-v1"
LIMIAR = 0.85
SUFIXOS = {
    "cia", "companhia", "da", "das", "de", "do", "dos", "e", "eireli", "empresarial", "epp", "limitada",
    "ltda", "me", "mei", "s/a", "sa", "sociedade", "ss", "unipessoal",
}
MAXIMO_DE_LINHAS = 50_000

LIBERADO, ANALISE, BLOQUEADO = "liberado", "analise", "bloqueado"
GRAVIDADE = {LIBERADO: 0, ANALISE: 1, BLOQUEADO: 2}
CLIENTE_ATIVO, EX_CLIENTE, PARTE_CONTRARIA = "cliente_ativo", "ex_cliente", "parte_contraria"

MENSAGENS_AO_CLIENTE = {
    LIBERADO: "Não encontramos impedimento na checagem inicial. Vamos seguir com a proposta.",
    ANALISE: "Recebemos a sua solicitação. Um advogado vai confirmar alguns pontos antes da proposta e retorna em seguida.",
    BLOQUEADO: "Agradecemos o contato. Por razões profissionais, não podemos atender esta demanda e recomendamos procurar outro escritório.",
}


@dataclass
class Registro:
    nome: str
    categoria: str
    documento: str = ""
    relacionado_a: str = ""


@dataclass
class Parte:
    nome: str
    documento: str = ""
    documento_invalido: bool = False


@dataclass
class Coincidencia:
    papel: str
    registro: Registro
    tipo: str
    semelhanca: float
    efeito: str
    motivo: str


@dataclass
class Resultado:
    decisao: str = LIBERADO
    coincidencias: list[Coincidencia] = field(default_factory=list)
    regra_versao: str = REGRA_VERSAO

    def motivos(self) -> list[str]:
        return [c.motivo for c in self.coincidencias]


def so_digitos(texto: str | None) -> str:
    return re.sub(r"\D", "", texto or "")


def so_ascii(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texto) if ord(c) < 128)


def tipo_de_documento(doc: str | None) -> str | None:
    return {14: "cnpj", 11: "cpf"}.get(len(so_digitos(doc)))


def razao(a: str, b: str) -> float:
    if not a and not b:
        return 1.0
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


class Checagem:
    def __init__(self, registros: list[Registro], sufixos=SUFIXOS, limiar: float = LIMIAR):
        self.registros = list(registros)
        self.sufixos = set(sufixos)
        self.limiar = limiar

    def normalizar(self, nome: str) -> str:
        bruto = so_ascii(nome).lower().replace("s/a", "sa").replace("s.a.", "sa")
        bruto = re.sub(r"[^a-z0-9 ]", " ", bruto)
        return " ".join(p for p in bruto.split() if p not in self.sufixos)

    def semelhanca(self, a: str, b: str) -> float:
        na, nb = self.normalizar(a), self.normalizar(b)
        if not na or not nb:
            return 0.0
        direta = razao(na, nb)
        ordenada = razao(" ".join(sorted(na.split(" "))), " ".join(sorted(nb.split(" "))))
        ta, tb = set(na.split(" ")), set(nb.split(" "))
        menor, maior = (ta, tb) if len(ta) <= len(tb) else (tb, ta)
        contido = 0.9 if len(menor) >= 2 and menor <= maior else 0.0
        return max(direta, ordenada, contido)

    def _comparar(self, parte: Parte, r: Registro):
        doc_p, doc_r = so_digitos(parte.documento), so_digitos(r.documento)
        tipo_p, tipo_r = tipo_de_documento(doc_p), tipo_de_documento(doc_r)
        sim = self.semelhanca(parte.nome, r.nome)
        if doc_p and doc_r and doc_p == doc_r:
            return "documento", 1.0
        if tipo_p == "cnpj" and tipo_r == "cnpj" and doc_p[:8] == doc_r[:8]:
            return "cnpj_raiz", sim
        if doc_p and doc_r and tipo_p == tipo_r:
            if tipo_p == "cpf" and self.normalizar(parte.nome) == self.normalizar(r.nome):
                return "homonimo", sim
            return None
        if self.normalizar(parte.nome) == self.normalizar(r.nome):
            return "nome_exato", 1.0
        if sim >= self.limiar:
            return "nome_parecido", sim
        return None

    def checar(self, solicitante: Parte, outra_parte: Parte | None) -> Resultado:
        res = Resultado()
        for r in self.registros:
            if outra_parte is not None and r.categoria in (CLIENTE_ATIVO, EX_CLIENTE):
                achado = self._comparar(outra_parte, r)
                if achado:
                    res.coincidencias.append(_efeito("outra_parte", r, *achado, outra_parte.documento_invalido))
            if r.categoria == PARTE_CONTRARIA:
                achado = self._comparar(solicitante, r)
                if achado:
                    res.coincidencias.append(_efeito("solicitante", r, *achado, solicitante.documento_invalido))
        for c in res.coincidencias:
            if GRAVIDADE[c.efeito] > GRAVIDADE[res.decisao]:
                res.decisao = c.efeito
        return res


def _fim(nome: str) -> str:
    return nome if nome.endswith(".") else nome + "."


def _quem(r: Registro) -> str:
    if r.categoria == CLIENTE_ATIVO:
        return f"o cliente ativo {r.nome}"
    if r.categoria == EX_CLIENTE:
        return f"o ex-cliente {r.nome}"
    return f"{r.nome}, que já foi parte contrária de {r.relacionado_a or 'um cliente'}"


def _efeito(papel: str, r: Registro, tipo: str, sim: float, doc_invalido: bool) -> Coincidencia:
    rotulo = "CPF" if tipo_de_documento(r.documento) == "cpf" else "CNPJ"
    sem_doc = (f"O {rotulo} informado é inválido, não dá para confirmar se é a mesma pessoa."
               if doc_invalido else f"Sem {rotulo} para confirmar.")
    quem = "Outra parte" if papel == "outra_parte" else "Solicitante"

    if tipo == "homonimo":
        return Coincidencia(papel, r, tipo, sim, LIBERADO,
                            f"Homônimo do cliente ativo {r.nome}, com CPF diferente. Registrado e liberado.")
    if tipo == "nome_parecido":
        extra = " Verificar se é o mesmo assunto (CED, art. 21)." if r.categoria == EX_CLIENTE else ""
        return Coincidencia(papel, r, tipo, sim, ANALISE,
                            f"{quem} pode ser {_quem(r)} (nome {int(sim * 100)}% parecido). {sem_doc}{extra}")
    if papel == "outra_parte" and r.categoria == CLIENTE_ATIVO and tipo == "nome_exato" \
            and tipo_de_documento(r.documento) == "cpf":
        motivo = ("O CPF informado é inválido, não dá para confirmar se é homônimo."
                  if doc_invalido else "Sem CPF para confirmar se é homônimo.")
        return Coincidencia(papel, r, tipo, sim, ANALISE, f"Mesmo nome do cliente ativo {_fim(r.nome)} {motivo}")
    if papel == "outra_parte" and r.categoria == CLIENTE_ATIVO:
        inicio = ("Outra parte é do mesmo grupo (CNPJ raiz) que o cliente ativo "
                  if tipo == "cnpj_raiz" else "Outra parte é cliente ativo: ")
        return Coincidencia(papel, r, tipo, sim, BLOQUEADO, inicio + _fim(r.nome))
    if papel == "outra_parte" and r.categoria == EX_CLIENTE:
        return Coincidencia(papel, r, tipo, sim, ANALISE,
                            f"Outra parte é ex-cliente: {_fim(r.nome)} Verificar se é o mesmo assunto (CED, art. 21).")
    return Coincidencia(papel, r, tipo, sim, ANALISE,
                        f"Solicitante já foi parte contrária de {_fim(r.relacionado_a or 'um cliente')}")


# ---------- leitura do CSV ----------

def _chave(texto: str) -> str:
    return "_".join(re.sub(r"[^a-z0-9]", " ", so_ascii(texto).lower()).split())


def categoria(texto: str) -> str | None:
    t = " ".join(re.sub(r"[^a-z0-9]", " ", so_ascii(texto).lower()).split())
    if t in ("cliente ativo", "ativo", "cliente"):
        return CLIENTE_ATIVO
    if t in ("ex cliente", "excliente", "ex"):
        return EX_CLIENTE
    if t in ("parte contraria", "contraria", "parte adversa", "adversa"):
        return PARTE_CONTRARIA
    return None


class CsvInvalido(Exception):
    pass


def ler_csv(texto: str) -> tuple[list[Registro], list[dict]]:
    texto = texto.lstrip("﻿")
    if not texto.strip():
        raise CsvInvalido("O arquivo está vazio.")
    primeira = texto.split("\n", 1)[0]
    sep = ";" if primeira.count(";") > primeira.count(",") else ","
    linhas = list(csv.reader(io.StringIO(texto), delimiter=sep))
    if len(linhas) - 1 > MAXIMO_DE_LINHAS:
        raise CsvInvalido(f"O arquivo passa de {MAXIMO_DE_LINHAS} linhas; divida em partes.")
    cab = [_chave(c) for c in linhas[0]]
    if "nome" not in cab or "tipo" not in cab:
        raise CsvInvalido("A primeira linha precisa ter o cabeçalho com as colunas nome e tipo "
                          "(e, se houver, documento e relacionado_a).")
    i_nome, i_tipo = cab.index("nome"), cab.index("tipo")
    i_doc = cab.index("documento") if "documento" in cab else -1
    i_rel = next((i for i, c in enumerate(cab) if c in ("relacionado_a", "relacionado")), -1)

    registros, recusadas = [], []
    for n, campos in enumerate(linhas[1:], start=2):
        if all(not c.strip() for c in campos):
            continue

        def campo(i):
            return campos[i].strip() if 0 <= i < len(campos) else ""

        nome = campo(i_nome)
        if not nome:
            recusadas.append({"linha": n, "motivo": "Sem nome."})
            continue
        cat = categoria(campo(i_tipo))
        if cat is None:
            recusadas.append({"linha": n, "motivo": "Tipo não reconhecido: use cliente ativo, ex-cliente ou parte contrária."})
            continue
        doc = so_digitos(campo(i_doc))
        if doc and tipo_de_documento(doc) is None:
            recusadas.append({"linha": n, "motivo": "Documento com número de dígitos errado (CPF tem 11, CNPJ 14)."})
            continue
        registros.append(Registro(nome, cat, doc, campo(i_rel)))
    return registros, recusadas


def _parte(nome: str | None, doc: str | None) -> Parte | None:
    if not nome:
        return None
    d = so_digitos(doc)
    return Parte(nome, d, documento_invalido=bool(d) and tipo_de_documento(d) is None)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Checagem de conflito de interesses contra a lista do escritório.")
    sub = ap.add_subparsers(dest="comando", required=True)
    v = sub.add_parser("validar")
    v.add_argument("lista")
    c = sub.add_parser("checar")
    c.add_argument("lista")
    c.add_argument("--solicitante", required=True)
    c.add_argument("--doc-solicitante", default="")
    c.add_argument("--outra-parte", default="")
    c.add_argument("--doc-outra-parte", default="")
    a = ap.parse_args(argv)

    try:
        with open(a.lista, encoding="utf-8-sig", errors="replace") as f:
            registros, recusadas = ler_csv(f.read())
    except CsvInvalido as e:
        print(json.dumps({"erro": str(e)}, ensure_ascii=False))
        return 1

    if a.comando == "validar":
        resumo = {k: sum(r.categoria == k for r in registros) for k in (CLIENTE_ATIVO, EX_CLIENTE, PARTE_CONTRARIA)}
        print(json.dumps({"registros": len(registros), "por_tipo": resumo, "recusadas": recusadas},
                         ensure_ascii=False, indent=2))
        return 0

    res = Checagem(registros).checar(_parte(a.solicitante, a.doc_solicitante), _parte(a.outra_parte, a.doc_outra_parte))
    saida = {
        "decisao": res.decisao,
        "regra_versao": res.regra_versao,
        "para_o_advogado": [
            {"motivo": c.motivo, "efeito": c.efeito, "tipo": c.tipo, "semelhanca": round(c.semelhanca, 4),
             "registro": asdict(c.registro)} for c in res.coincidencias
        ],
        "mensagem_ao_cliente": MENSAGENS_AO_CLIENTE[res.decisao],
        "linhas_recusadas_na_lista": len(recusadas),
    }
    print(json.dumps(saida, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
