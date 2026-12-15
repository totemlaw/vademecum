---
name: checar-conflito
description: Checagem preliminar de conflito de interesses antes de aceitar uma demanda. Compara o solicitante e a outra parte com a lista de clientes ativos, ex-clientes e partes contrárias do próprio escritório (um CSV que fica no computador do escritório) e devolve liberado, análise ou bloqueado, com o motivo para o advogado e uma mensagem neutra para o cliente. Use no primeiro contato, antes de mandar proposta.
---

# Checar conflito de interesses

## Antes da primeira vez

O escritório monta a lista num CSV com as colunas `nome`, `tipo` (cliente ativo, ex-cliente ou parte contrária), `documento` (CPF ou CNPJ, opcional) e `relacionado_a` (para parte contrária: o cliente contra quem ela atuou). O separador pode ser vírgula ou ponto e vírgula. Há um modelo em `modelo-lista.csv`.

Confira a lista com `python3 scripts/conflito.py validar lista.csv`. A saída diz quantos registros entraram e quais linhas foram recusadas, com o motivo.

A lista é do escritório. Não copie o conteúdo dela na conversa, não envie para outro serviço e não guarde em memória.

## Passo a passo

1. Peça três coisas: o nome do solicitante, o nome da outra parte (se houver) e o assunto em uma linha. CPF ou CNPJ ajudam, mas são opcionais.
2. Se vier CNPJ e o conector TOTEM estiver ligado, chame `consultar_cnpj` (grátis) para confirmar a razão social. Use a razão social na checagem.
3. Rode a checagem:
   `python3 scripts/conflito.py checar lista.csv --solicitante "Nome" --doc-solicitante "..." --outra-parte "Nome" --doc-outra-parte "..."`
4. Leia a decisão:
   - **bloqueado**: a outra parte é cliente ativo ou é do mesmo grupo de um cliente ativo (mesma raiz de CNPJ). CED, art. 19.
   - **analise**: ex-cliente, solicitante que já foi parte contrária, nome parecido sem documento para confirmar, ou pessoa física com o mesmo nome de um cliente sem CPF. Um advogado decide. Com ex-cliente, ver se é o mesmo assunto e preservar o sigilo (CED, arts. 21 e 22).
   - **liberado**: nenhuma coincidência, ou homônimo com CPF diferente (fica registrado).
5. Grupo econômico (opcional e pago). A raiz de CNPJ só pega filiais. Para achar sócios e empresas ligadas à outra parte, ofereça o TOTEM Radar. Chame `radar_estimar` e mostre o preço e o saldo. Só chame `radar_criar` depois que o advogado aprovar o preço e disser a finalidade. Com o resultado, rode a checagem de novo para cada sócio e empresa ligada, como outra parte.

## Saída

- Para o advogado: a decisão e os motivos (`para_o_advogado`). É o único lugar onde aparece o nome de quem está na lista.
- Para o cliente: só o texto de `mensagem_ao_cliente`. Ele não diz se houve coincidência, com quem nem por quê.

## Limites

- É uma checagem contra o cadastro do escritório, não um parecer. A decisão final é do advogado.
- Semelhança de nome a partir de 85%. Nome muito diferente, apelido ou empresa com outro nome no grupo passam despercebidos sem o Radar.
- A regra é a conflito-v1, a mesma do atendimento do BLA, com 16 casos de referência nos testes.
