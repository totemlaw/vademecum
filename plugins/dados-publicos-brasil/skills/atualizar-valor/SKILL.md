---
name: atualizar-valor
description: Atualiza um valor por índice oficial (IPCA, INPC, IGP-M, IPCA-E) com séries do Banco Central e calcula juros, inclusive pela taxa legal da Lei 14.905/2024. Use para atualizar débito, condenação, aluguel ou valor de contrato.
---

# Atualizar valor

Use `correcao_monetaria` com o valor, o mês inicial, o mês final e o índice.

- Desde 30/08/2024, sem índice ou taxa no contrato ou na decisão, o Código Civil manda corrigir pelo IPCA (art. 389, parágrafo único) e aplicar juros pela taxa legal, que é a Selic menos o IPCA (art. 406). Use `juros="taxa_legal"` nesses casos.
- Antes disso, ou quando o título fixar outro critério, siga o título e diga qual critério usou.
- Se a ferramenta devolver meses sem dado, avise: o índice do mês pode ainda não ter saído.

Mostre o fator, o valor corrigido, os juros e o total, e diga que é cálculo de apoio.
