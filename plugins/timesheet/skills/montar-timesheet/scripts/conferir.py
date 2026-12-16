"""Confere um timesheet em CSV e soma as horas por cliente e caso.

Uso:
  python3 conferir.py timesheet.csv
  python3 conferir.py timesheet.csv --virgula --saida timesheet-virgula.csv
"""
import argparse
import csv
import sys
from collections import OrderedDict

COLUNAS = ["data", "cliente", "caso", "atividade", "inicio", "fim", "duracao",
           "faturavel", "fonte", "status", "observacao"]
FATURAVEL = {"sim", "nao", "a confirmar"}
STATUS = {"confirmado", "a confirmar"}


def minutos(hhmm):
    if not hhmm:
        return None
    h, m = hhmm.strip().split(":")
    if not (h.isdigit() and m.isdigit()) or int(m) > 59:
        raise ValueError(hhmm)
    return int(h) * 60 + int(m)


def hhmm(total):
    return f"{total // 60:02d}:{total % 60:02d}"


def conferir(linhas):
    problemas, a_confirmar = [], []
    por_caso = OrderedDict()
    total = 0
    for n, l in enumerate(linhas, start=2):
        try:
            dur = minutos(l.get("duracao", ""))
            ini = minutos(l.get("inicio", ""))
            fim = minutos(l.get("fim", ""))
        except ValueError as e:
            problemas.append(f"linha {n}: horário inválido {e}")
            continue
        if ini is not None and fim is not None and dur is not None and fim - ini != dur:
            problemas.append(f"linha {n}: duração {l['duracao']} não bate com {l['inicio']} a {l['fim']}")
        if l.get("faturavel", "").strip() not in FATURAVEL:
            problemas.append(f"linha {n}: faturavel deve ser sim, nao ou a confirmar")
        st = l.get("status", "").strip()
        if st not in STATUS:
            problemas.append(f"linha {n}: status deve ser confirmado ou a confirmar")
        if st == "confirmado" and (dur is None or not l.get("cliente", "").strip()):
            problemas.append(f"linha {n}: linha confirmada precisa de cliente e duração")
        if st == "a confirmar":
            a_confirmar.append(f"linha {n}: {l.get('atividade', '')} ({l.get('observacao', '') or 'sem motivo'})")
        if dur:
            chave = (l.get("cliente", "").strip() or "(sem cliente)", l.get("caso", "").strip() or "(sem caso)")
            por_caso[chave] = por_caso.get(chave, 0) + dur
            total += dur
    return problemas, a_confirmar, por_caso, total


def ler(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        amostra = f.read(2048)
        f.seek(0)
        sep = ";" if amostra.count(";") >= amostra.count(",") else ","
        leitor = csv.DictReader(f, delimiter=sep)
        faltam = [c for c in COLUNAS if c not in (leitor.fieldnames or [])]
        return list(leitor), faltam


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--virgula", action="store_true", help="grava a saída com vírgula como separador")
    ap.add_argument("--saida")
    a = ap.parse_args(argv)
    linhas, faltam = ler(a.arquivo)
    if faltam:
        print("Faltam colunas: " + ", ".join(faltam))
        return 1
    problemas, a_confirmar, por_caso, total = conferir(linhas)
    print(f"Total do período: {hhmm(total)}")
    for (cliente, caso), m in por_caso.items():
        print(f"- {cliente} / {caso}: {hhmm(m)}")
    if a_confirmar:
        print(f"A confirmar ({len(a_confirmar)}):")
        for x in a_confirmar:
            print("- " + x)
    if problemas:
        print("Problemas:")
        for p in problemas:
            print("- " + p)
    if a.saida:
        with open(a.saida, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUNAS, delimiter="," if a.virgula else ";")
            w.writeheader()
            for l in linhas:
                w.writerow({c: l.get(c, "") for c in COLUNAS})
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
