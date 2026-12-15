---
name: cotar-e-propor
description: Calcula honorários pela tabela do próprio escritório e monta a proposta de honorários pronta para enviar (Markdown e HTML que imprime em PDF). A faixa de preço sobe pelo porte do documento (páginas e valor envolvido), com urgência, idioma estrangeiro e rodadas extras quando a tabela prevê. Use quando alguém pedir orçamento, cotação ou proposta de um serviço jurídico.
---

# Cotar e propor

## Antes da primeira vez

Copie `tabela-modelo.json` e troque os dados do escritório, os preços de cada faixa, os limites de porte, os acréscimos e a lista de serviços. Os valores do modelo são fictícios. Liste os serviços com `python3 scripts/cotar.py servicos tabela.json`.

## Passo a passo

1. Entenda o serviço. Use `servicos` para achar o código; o script também aceita o nome ou um sinônimo. Se não houver serviço parecido na tabela ou ele estiver em "sob consulta", diga que o advogado vai cotar e pare.
2. Pergunte o que mexe no preço, uma coisa por vez: número de páginas, valor envolvido no documento, idioma e se há urgência. O que a pessoa não souber fica de fora.
3. Antes da proposta, faça a checagem de conflito de interesses, se o escritório tiver o plugin `conflito-de-interesse`.
4. Calcule: `python3 scripts/cotar.py cotar tabela.json --servico S01 --paginas 20 --valor 120000 --urgencia`. A saída traz a faixa, o motivo quando a faixa subiu, cada linha do cálculo, o total por extenso e o prazo.
5. Monte a proposta: `python3 scripts/cotar.py proposta tabela.json --servico S01 --cliente "Nome" --objeto "Revisão do contrato de fornecimento com a empresa X" --forma a_vista --saida proposta`. Saem `proposta.md` e `proposta.html`. Para PDF, imprima o HTML ou use a ferramenta de documentos que estiver disponível.
6. Mostre o total e a proposta ao advogado antes de enviar. Quem manda é o advogado.

## Saída

- O valor total, com a faixa e o motivo, em uma linha.
- O arquivo da proposta.

## Limites

- O preço é o da tabela do escritório. O script não negocia nem dá desconto.
- A proposta não é parecer: o modelo diz isso ao cliente.
- Confira se os preços respeitam a tabela de honorários da Seccional da OAB.
