"""Validação do número único de processo (Resolução CNJ 65/2008)."""
import re

SEGMENTOS = {
    "1": "STF", "2": "CNJ", "3": "STJ", "4": "Justiça Federal", "5": "Justiça do Trabalho",
    "6": "Justiça Eleitoral", "7": "Justiça Militar da União", "8": "Justiça Estadual",
    "9": "Justiça Militar Estadual",
}

UFS_TJ = ["AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA",
          "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SE", "SP", "TO"]


def _digitos(numero: str) -> str:
    return re.sub(r"\D", "", numero or "")


def calcular_dv(nnnnnnn: str, aaaa: str, j: str, tr: str, oooo: str) -> str:
    resto = int(f"{nnnnnnn}{aaaa}{j}{tr}{oooo}00") % 97
    return f"{98 - resto:02d}"


def validar(numero: str) -> dict:
    d = _digitos(numero)
    if len(d) != 20:
        return {"numero": numero, "valido": False,
                "motivo": f"O número CNJ tem 20 dígitos; este tem {len(d)}."}
    n, dv, a, j, tr, o = d[0:7], d[7:9], d[9:13], d[13], d[14:16], d[16:20]
    esperado = calcular_dv(n, a, j, tr, o)
    formatado = f"{n}-{dv}.{a}.{j}.{tr}.{o}"
    out = {"numero": formatado, "ano": int(a), "segmento": SEGMENTOS.get(j, "desconhecido"),
           "tribunal_codigo": tr, "origem": o}
    if j == "8" and 1 <= int(tr) <= 27:
        uf = UFS_TJ[int(tr) - 1]
        out["tribunal"] = "TJDFT" if uf == "DF" else "TJ" + uf
    elif j == "4":
        out["tribunal"] = f"TRF{int(tr)}"
    elif j == "5" and int(tr) > 0:
        out["tribunal"] = f"TRT{int(tr)}"
    if dv != esperado:
        out.update(valido=False, motivo=f"Dígito verificador errado: veio {dv}, o certo seria {esperado}. "
                                        "Esse número não pode existir.")
    else:
        out.update(valido=True, motivo="Dígito verificador confere. Isso não prova que o processo existe.")
    return out
