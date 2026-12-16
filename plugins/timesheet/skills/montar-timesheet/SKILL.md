---
name: montar-timesheet
description: Monta o timesheet do advogado a partir da agenda e dos e-mails de um dia ou de uma semana, com as horas por cliente e por caso (data, cliente, caso, atividade, duração e se é faturável), numa planilha CSV para importar no sistema do escritório (Legal One, Astrea, ADVBOX e outros). Use quando alguém pedir timesheet, lançamento de horas, apontamento de horas ou relatório de horas por cliente.
---

# Montar o timesheet

## Regra principal

Nunca invente horas. Toda linha vem de um compromisso da agenda, de um e-mail ou do que a pessoa disse. O que não tiver horário claro, cliente claro ou caso claro entra com o status "a confirmar".

## Passo a passo

1. Confirme o período. Se a pessoa não disse, use o dia de hoje.
2. Leia a agenda do período pelo conector de agenda que a pessoa já tem. Sem conector, peça que ela cole a lista de compromissos.
3. Se houver conector de e-mail, leia os e-mails enviados pela própria pessoa no período. Um e-mail enviado mostra que houve trabalho naquele caso, mas não mostra quanto tempo levou: ele só vira linha com duração se a pessoa informar o tempo. Sem isso, a linha vai com duração em branco e status "a confirmar".
4. Deixe de fora compromissos pessoais (almoço, médico, academia, família). Na dúvida, pergunte.
5. Ligue cada compromisso ou e-mail a um cliente e a um caso pelo título, pelos participantes e pelo assunto. Se o escritório tiver uma lista de clientes e casos, use os nomes dela.
6. Pergunte só o que faltar, de uma vez e em poucas linhas: o cliente de uma reunião sem nome, o tempo gasto num e-mail longo, se uma atividade é faturável. Não pergunte o que já está claro.
7. Monte a planilha no formato de `modelo-timesheet.csv`.
8. Confira com `python3 scripts/conferir.py timesheet.csv`. O script aponta coluna errada, duração que não bate com início e fim, e soma as horas por cliente e caso.
9. Mostre à pessoa o total do período, o total por cliente e a lista do que está "a confirmar". Entregue o arquivo. Não envie a planilha a ninguém e não lance horas em sistema nenhum.

## Colunas

| Coluna | O que vai |
| --- | --- |
| data | AAAA-MM-DD |
| cliente | nome do cliente, como o escritório usa |
| caso | número do processo ou nome do caso |
| atividade | descrição curta e neutra, como "Reunião com o cliente sobre o contrato de fornecimento" |
| inicio | HH:MM, quando houver |
| fim | HH:MM, quando houver |
| duracao | HH:MM |
| faturavel | sim, nao ou a confirmar |
| fonte | agenda, e-mail ou informado |
| status | confirmado ou a confirmar |
| observacao | o motivo do "a confirmar" |

Separador ponto e vírgula, que é o padrão do Excel no Brasil. Se o sistema do escritório pedir vírgula ou outro nome de coluna, ajuste antes de importar: `python3 scripts/conferir.py timesheet.csv --virgula --saida timesheet-virgula.csv`.

## Faturável

Sem regra do escritório, marque "a confirmar". Com regra (por exemplo, "reunião interna não fatura"), aplique e diga qual regra usou.

## Sigilo

Na coluna atividade, descreva o trabalho sem copiar trechos de e-mails ou detalhes do caso que o cliente não precisa ver na fatura. A planilha fica com a pessoa.

## Limites

- Arredondamento (por exemplo, frações de 6 minutos) só se a pessoa pedir ou o escritório tiver essa regra.
- O Claude não sabe quanto tempo a pessoa passou num documento. Tempo de redação só entra se ela informar.
