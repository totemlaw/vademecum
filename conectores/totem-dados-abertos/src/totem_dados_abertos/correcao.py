"""Correção monetária e juros com séries do Banco Central (SGS)."""
from datetime import date

# Códigos de séries mensais do SGS (variação % no mês)
SERIES = {
    "IPCA": 433,
    "INPC": 188,
    "IGP-M": 189,
    "IPCA-E": 10764,
    "SELIC": 4390,  # Selic acumulada no mês, % a.m.
}


def _mes(s: str) -> date:
    s = s.strip()
    if "/" in s:
        partes = s.split("/")
        if len(partes) == 2:
            return date(int(partes[1]), int(partes[0]), 1)
        return date(int(partes[2]), int(partes[1]), 1)
    y, m = s.split("-")[:2]
    return date(int(y), int(m), 1)


def meses_entre(inicio: date, fim: date) -> list[date]:
    out, d = [], inicio
    while d <= fim:
        out.append(d)
        d = date(d.year + (d.month // 12), d.month % 12 + 1, 1)
    return out


def fator(variacoes: dict[date, float], meses: list[date]) -> tuple[float, list[str]]:
    f, faltando = 1.0, []
    for m in meses:
        if m in variacoes:
            f *= 1 + variacoes[m] / 100
        else:
            faltando.append(m.strftime("%m/%Y"))
    return f, faltando


def taxa_legal_mensal(selic: float, ipca: float) -> float:
    """Taxa legal do art. 406, §§1º e 3º, do Código Civil (Lei 14.905/2024): Selic menos IPCA, nunca negativa.

    Usa a forma ((1 + Selic) / (1 + IPCA)) - 1. Confira com a calculadora do Banco Central.
    """
    t = ((1 + selic / 100) / (1 + ipca / 100) - 1) * 100
    return max(t, 0.0)


def calcular(valor: float, mes_inicial: str, mes_final: str, indice: str,
             series: dict[str, dict[date, float]], juros: str = "nenhum") -> dict:
    ini, fim = _mes(mes_inicial), _mes(mes_final)
    meses = meses_entre(ini, fim)
    indice = indice.upper()
    if indice not in SERIES:
        raise ValueError(f"Índice não suportado: {indice}. Use um de {sorted(SERIES)}.")
    f, faltando = fator(series[indice], meses)
    corrigido = valor * f
    out = {
        "valor_original": round(valor, 2),
        "indice": indice,
        "periodo": f"{ini.strftime('%m/%Y')} a {fim.strftime('%m/%Y')}",
        "fator_correcao": round(f, 8),
        "valor_corrigido": round(corrigido, 2),
        "meses_sem_dado": faltando,
    }
    if juros == "simples_1_am":
        j = 0.01 * len(meses)
        out.update(juros="1% ao mês, simples", juros_percentual=round(j * 100, 4),
                   valor_juros=round(corrigido * j, 2), total=round(corrigido * (1 + j), 2))
    elif juros == "taxa_legal":
        soma = 0.0
        for m in meses:
            s, i = series["SELIC"].get(m), series["IPCA"].get(m)
            if s is None or i is None:
                faltando.append(m.strftime("%m/%Y") + " (Selic ou IPCA)")
                continue
            soma += taxa_legal_mensal(s, i)
        out.update(juros="taxa legal (Selic menos IPCA, art. 406 do CC)", juros_percentual=round(soma, 4),
                   valor_juros=round(corrigido * soma / 100, 2),
                   total=round(corrigido * (1 + soma / 100), 2))
    out["aviso"] = ("Cálculo de apoio com séries públicas do Banco Central. Não substitui o cálculo "
                    "do contador judicial nem a tabela do tribunal.")
    return out
