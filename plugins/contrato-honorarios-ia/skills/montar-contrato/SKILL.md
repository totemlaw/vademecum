---
name: montar-contrato
description: Monta o contrato de honorários de uma demanda já cotada, com cláusula de uso de inteligência artificial (Recomendação CFOAB nº 001/2024), gera o texto com código de verificação SHA-256 e registra o aceite do cliente. Use quando o advogado pedir o contrato depois do aceite da proposta, ou pedir para registrar o aceite de um contrato.
---

# Contrato de honorários com cláusula de IA

## Antes de começar
- O contrato parte de uma proposta já aceita pelo cliente. Sem proposta aceita, pare e diga isso ao advogado.
- O modelo é genérico. O advogado responsável revisa o texto antes do primeiro uso e ajusta o que for do escritório (multa, juros, foro, prazo de guarda, fornecedores de IA).
- Não use dados de cliente em exemplos nem guarde o contrato fora da pasta que o advogado indicar.

## Passo a passo
1. Peça ao advogado os campos de `dados-exemplo.json` que ainda faltam: número do contrato e da proposta, dados do contratante, valor, prazo em dias úteis, forma de pagamento, finalidades e fornecedores de IA, e se há assistente virtual no atendimento.
2. Salve um `dados.json` na pasta do advogado e rode:
   `python3 scripts/contrato.py montar dados.json --saida <pasta>/contrato`
   Saem `contrato.md`, `contrato.html` (código SHA-256 no rodapé) e `contrato.registro.json`.
3. Se faltar campo, o script devolve a lista. Pergunte só o que faltou.
4. Mostre ao advogado o valor por extenso, o prazo e a cláusula 6 antes de enviar.
5. O envio ao cliente é do advogado. Para o aceite, sugira uma destas formas:
   - a ferramenta de assinatura eletrônica que o escritório já usa (envie o `contrato.html` ou um PDF dele);
   - resposta escrita do cliente, por e-mail ou mensagem, repetindo as confirmações do fim do contrato.
6. Quando o cliente responder, registre:
   `python3 scripts/contrato.py aceite <pasta>/contrato.registro.json --nome "<nome>" --le-e-aceita sim --ia autorizo|nao_autorizo --dados sim --meio "<como e quando>"`
   O script confere se o texto não mudou desde a geração. Se mudou, gere de novo e reenvie.

## Regras da cláusula de IA (Recomendação CFOAB nº 001/2024)
- O cliente é avisado antes do uso de IA, por escrito e em linguagem clara (itens 4.1 e 4.2).
- O aviso diz para que a IA serve, benefícios e limites, riscos, medidas de segurança e a possibilidade de revisão humana (item 4.2.1).
- O consentimento é expresso, pela assinatura ou pela confirmação escrita (item 4.3.1).
- O cliente pode recusar. Se recusar, ofereça a alternativa sem IA e, se mudar prazo ou valor, nova proposta (item 4.3.2).
- O documento assinado fica guardado até o fim da prestação do serviço (item 4.3.3).
- Assistente virtual se apresenta como máquina (item 2.4).

## Nunca
- Marcar as caixas de confirmação pelo cliente nem registrar aceite que o cliente não deu.
- Enviar o contrato, assinar ou aceitar termos de ferramenta de assinatura em nome do advogado.
- Usar a resposta "não autorizo IA" como motivo para recusar o cliente.

## Saída
- Resumo de uma linha: número do contrato, valor, prazo e se há cláusula de assistente virtual.
- Caminho dos três arquivos e o código SHA-256.
- Depois do aceite: quem aceitou, a resposta sobre IA, o meio e a data.

## Limites
- Regras nacionais (CED e Recomendação CFOAB nº 001/2024), conferidas em 14/12/2026. Seccionais podem ter regras próprias.
- O código SHA-256 prova que o texto não mudou. Ele não substitui assinatura eletrônica com certificado quando a lei ou o cliente exigir.
