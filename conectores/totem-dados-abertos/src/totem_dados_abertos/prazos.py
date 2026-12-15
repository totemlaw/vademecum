"""Contagem de prazos processuais em dias úteis (CPC, arts. 216, 219, 220 e 224).

Escolhas documentadas (12/12/2026):
- Carnaval (segunda e terça), Sexta-feira Santa, Corpus Christi e 8/12 contam como dias sem
  expediente forense. Base: Lei 5.010/1966, art. 62 (Justiça Federal), Portaria STJ 1.010/2025
  (Corpus Christi como ponto facultativo) e calendários de 2026 do TJSP, TJGO, TJCE e TJAC.
- Quarta-feira de Cinzas: os tribunais fazem coisas diferentes (STF, STJ e TJCE: ponto facultativo
  até 14h; TJGO: até 12h; TJSP: atendimento a partir das 13h; TRT-2, TRT-3 e TJAC: sem expediente
  o dia todo). A calculadora trata o dia como de expediente reduzido: conta no meio do prazo, mas
  não pode ser o primeiro dia da contagem nem o dia do vencimento (CPC, art. 224, §1º). Se o
  tribunal fechar o dia todo, informe a data em feriados_extras.
- Na dúvida, a calculadora erra para o lado seguro: um dia não útil a menos adianta o vencimento;
  um a mais poderia fazer perder o prazo.
"""
from datetime import date, timedelta

from .feriados_estaduais import FERIADOS_ESTADUAIS, MOVEIS_ESTADUAIS, NOTAS_UF, UFS, UFS_FORA


def pascoa(ano: int) -> date:
    a = ano % 19
    b, c = divmod(ano, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return date(ano, mes, dia)


def feriados_nacionais(ano: int) -> dict:
    """Feriados nacionais (Lei 662/1949 e seguintes) e dias sem expediente forense comuns aos tribunais."""
    p = pascoa(ano)
    f = {
        date(ano, 1, 1): "Confraternização Universal",
        p - timedelta(days=48): "Segunda-feira de Carnaval (sem expediente forense)",
        p - timedelta(days=47): "Terça-feira de Carnaval (sem expediente forense)",
        p - timedelta(days=2): "Sexta-feira Santa",
        date(ano, 4, 21): "Tiradentes",
        date(ano, 5, 1): "Dia do Trabalho",
        p + timedelta(days=60): "Corpus Christi (ponto facultativo no Judiciário, sem expediente)",
        date(ano, 9, 7): "Independência",
        date(ano, 10, 12): "Nossa Senhora Aparecida",
        date(ano, 11, 2): "Finados",
        date(ano, 11, 15): "Proclamação da República",
        date(ano, 12, 8): "Dia da Justiça",
        date(ano, 12, 25): "Natal",
    }
    if ano >= 2024:
        f[date(ano, 11, 20)] = "Dia Nacional de Zumbi e da Consciência Negra (Lei 14.759/2023)"
    return f


def feriados_justica_federal(ano: int) -> dict:
    """Dias a mais na Justiça Federal pela Lei 5.010/1966, art. 62, II e IV."""
    p = pascoa(ano)
    return {
        p - timedelta(days=4): "Quarta-feira Santa (Lei 5.010/1966, art. 62, II)",
        p - timedelta(days=3): "Quinta-feira Santa (Lei 5.010/1966, art. 62, II)",
        date(ano, 8, 11): "11 de agosto (Lei 5.010/1966, art. 62, IV)",
        date(ano, 11, 1): "Todos os Santos (Lei 5.010/1966, art. 62, IV)",
    }


def feriados_estaduais(uf: str, ano: int) -> dict:
    """Feriados estaduais confirmados da UF (veja feriados_estaduais.py para as fontes)."""
    out = {}
    for mes, dia, nome, fonte, desde in FERIADOS_ESTADUAIS.get(uf, []):
        if desde is None or ano >= desde:
            out[date(ano, mes, dia)] = f"{nome} ({fonte})"
    for dias, nome, fonte, desde in MOVEIS_ESTADUAIS.get(uf, []):
        if desde is None or ano >= desde:
            out[pascoa(ano) + timedelta(days=dias)] = f"{nome} ({fonte})"
    return out


def quarta_de_cinzas(ano: int) -> date:
    return pascoa(ano) - timedelta(days=46)


def em_recesso(d: date) -> bool:
    """CPC, art. 220: prazos suspensos de 20 de dezembro a 20 de janeiro, inclusive."""
    return (d.month == 12 and d.day >= 20) or (d.month == 1 and d.day <= 20)


def _parse(s: str) -> date:
    s = s.strip()
    if "/" in s:
        dd, mm, aa = s.split("/")
        return date(int(aa), int(mm), int(dd))
    return date.fromisoformat(s)


def calcular(data_publicacao: str, dias: int, feriados_extras: list[str] | None = None,
             considerar_recesso: bool = True, dias_corridos: bool = False, uf: str | None = None,
             justica_federal: bool = False) -> dict:
    """Conta o prazo a partir da data em que se considera feita a intimação.

    Pelo art. 224 do CPC, exclui-se o dia do começo e o prazo começa no primeiro dia útil seguinte.
    """
    sigla = (uf or "").strip().upper() or None
    if sigla and sigla not in UFS:
        return {"erro": f"UF desconhecida: {uf}. Use a sigla, por exemplo SP, RJ ou MG."}
    inicio = _parse(data_publicacao)
    extras = {_parse(x) for x in (feriados_extras or [])}
    usados: dict[str, str] = {}

    def nao_uteis(ano: int) -> dict:
        f = feriados_nacionais(ano)
        if justica_federal:
            f = {**feriados_justica_federal(ano), **f}
        if sigla:
            f = {**feriados_estaduais(sigla, ano), **f}
        return f

    def util(d: date) -> bool:
        if d.weekday() >= 5:
            return False
        nomes = nao_uteis(d.year)
        if d in nomes:
            usados[d.isoformat()] = nomes[d]
            return False
        if d in extras:
            usados[d.isoformat()] = "Feriado ou suspensão informado pelo usuário"
            return False
        if considerar_recesso and em_recesso(d):
            usados[d.isoformat()] = "Recesso forense (CPC, art. 220)"
            return False
        return True

    def reduzido(d: date) -> bool:
        if d == quarta_de_cinzas(d.year):
            usados[d.isoformat()] = ("Quarta-feira de Cinzas: expediente reduzido, não começa nem vence "
                                     "prazo (CPC, art. 224, §1º)")
            return True
        return False

    d = inicio
    contados = 0
    while contados < dias:
        d += timedelta(days=1)
        if dias_corridos:
            if considerar_recesso and em_recesso(d):
                continue
            contados += 1
        elif util(d):
            if contados == 0 and reduzido(d):
                continue
            contados += 1
    # vencimento em dia não útil ou de expediente reduzido passa para o primeiro dia útil seguinte (art. 224, §1º)
    while not util(d) or reduzido(d):
        d += timedelta(days=1)

    considerados = [
        "Sábados, domingos e feriados nacionais (Lei 662/1949, Lei 6.802/1980, Lei 14.759/2023)",
        "Dias sem expediente forense: Carnaval (segunda e terça), Sexta-feira Santa, Corpus Christi e 8/12 (Dia da Justiça)",
        "Quarta-feira de Cinzas como expediente reduzido (CPC, art. 224, §1º)",
    ]
    if considerar_recesso:
        considerados.append("Recesso de 20/12 a 20/1 (CPC, art. 220)")
    if justica_federal:
        considerados.append("Justiça Federal: quarta e quinta-feira santas, 11/8 e 1/11 (Lei 5.010/1966, art. 62)")
    nota_uf = None
    if sigla:
        if sigla in UFS_FORA:
            considerados.append(f"Feriados estaduais de {sigla}: nenhum incluído automaticamente")
            nota_uf = UFS_FORA[sigla]
        else:
            lista = [f"{dd:02d}/{mm:02d} {n}" for mm, dd, n, _, _ in FERIADOS_ESTADUAIS.get(sigla, [])]
            lista += [n for _, n, _, _ in MOVEIS_ESTADUAIS.get(sigla, [])]
            considerados.append(f"Feriados estaduais de {sigla}: " + ("; ".join(lista) if lista else
                                "nenhum em dia útil além dos nacionais"))
            nota_uf = NOTAS_UF.get(sigla)
    if extras:
        considerados.append("Datas informadas em feriados_extras: " +
                            ", ".join(sorted(x.strftime("%d/%m/%Y") for x in extras)))

    aviso = ("Feriados municipais, pontos facultativos e suspensões de expediente do tribunal "
             "(inclusive indisponibilidade do sistema) não entram sozinhos: informe as datas em feriados_extras. ")
    if not sigla:
        aviso += "Nenhuma UF informada: feriados estaduais não foram considerados; passe o parâmetro uf. "
    if not justica_federal:
        aviso += ("Muitos tribunais também fecham na quarta e na quinta-feira santas; a conta só os inclui "
                  "com justica_federal=true ou em feriados_extras. ")
    aviso += "Confira no calendário oficial do tribunal antes de protocolar."
    out = {
        "data_publicacao": inicio.isoformat(),
        "dias": dias,
        "tipo": "corridos" if dias_corridos else "úteis",
        "uf": sigla,
        "vencimento": d.isoformat(),
        "vencimento_br": d.strftime("%d/%m/%Y"),
        "feriados_considerados": considerados,
        "dias_nao_uteis_considerados": dict(sorted(usados.items())),
        "aviso": aviso,
    }
    if nota_uf:
        out["nota_uf"] = nota_uf
    return out
