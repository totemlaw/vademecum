---
name: calcular-prazo
description: Calcula o vencimento de prazo processual em dias úteis pelo CPC, com feriados nacionais, feriados estaduais confirmados, dias sem expediente forense e recesso de fim de ano. Use quando perguntarem até quando vai um prazo, quando vence a contestação, o recurso ou a manifestação.
---

# Calcular prazo

Use `calcular_prazo` com a data em que a intimação se considera feita, o número de dias e a `uf` do tribunal.

- Sempre pergunte o estado do tribunal se não estiver claro e passe em `uf` (SP, RJ, MG...). Sem `uf`, a conta ignora feriados estaduais.
- No DJEN e no DJe, a publicação é o primeiro dia útil depois da disponibilização (CPC, art. 224, §2º). Se o usuário der a data de disponibilização, avance para o dia útil seguinte antes de chamar.
- Justiça Federal: passe `justica_federal=true` (quarta e quinta-feira santas, 11/8 e 1/11, Lei 5.010/1966, art. 62).
- Quarta-feira de Cinzas conta no meio do prazo, mas não começa nem vence prazo (CPC, art. 224, §1º). Se o tribunal fechar o dia todo, passe a data em `feriados_extras`.
- Acre: as datas estaduais mudam por lei a cada ano e não entram sozinhas. Peça as datas da portaria do TJAC.
- Prazo em dobro (Fazenda, Defensoria, litisconsortes com procuradores diferentes em autos físicos) muda o número de dias. Pergunte se não estiver claro.
- Juizados e processo do trabalho têm regras próprias. Diga isso quando o caso for de lá.
- Peça ao usuário os feriados municipais, os pontos facultativos e as suspensões do tribunal, e passe em `feriados_extras`.

Responda com a data de vencimento, a lista `feriados_considerados`, os dias não úteis que caíram no prazo e o aviso de que feriados municipais e suspensões do tribunal precisam ser informados. Termine com o lembrete de conferir no calendário do tribunal.
