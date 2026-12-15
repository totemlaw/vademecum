---
name: verificar-citacoes
description: Confere as citações de uma peça, parecer ou minuta (leis, artigos, súmulas, temas, acórdãos e números de processo) antes de protocolar ou enviar. Use quando pedirem para conferir, verificar ou checar citações, jurisprudência ou precedentes, ou ao revisar texto jurídico escrito com IA.
---

# Verificar citações

Tribunais brasileiros já multaram partes e oficiaram a OAB por jurisprudência inventada por IA. Esta skill confere cada citação nas fontes disponíveis e devolve um quadro que o advogado consegue checar em minutos.

## Passos

1. Extraia todas as citações do texto: lei e artigo, súmula, súmula vinculante, tema repetitivo ou de repercussão geral, acórdão por classe e número (REsp, AREsp, AgInt, HC, RE, ARE), número de processo no padrão CNJ e trecho entre aspas atribuído a julgado. Guarde onde cada uma aparece.
2. Para cada número CNJ, chame `validar_numero_cnj`. Dígito errado quer dizer que o número não pode existir: essa é a única situação em que a resposta é "número inválido".
3. Mande leis, súmulas, temas e acórdãos para `conferir_lei` do conector TOTEM, em lotes. Ela confere na base própria (legislação federal e julgados do STJ, TJDFT, TJRJ e TJAM).
4. Para número CNJ válido que a base não achou, chame `djen_comunicacoes`. Se houver publicação no DJEN, o processo existe; diga isso e que o conteúdo citado não foi conferido.
5. Quando a citação vier com trecho entre aspas e a base devolver a ementa, compare o sentido. Se a ementa trata de outro assunto, marque "conteúdo não confere".
6. Não use busca por assunto para verificar citação. Ela devolve julgados que só citam o número procurado.

## Saída

Uma tabela com: citação, onde aparece, resultado e o que fazer. Só existem quatro resultados:

- Conferido: achado na base, com o assunto batendo.
- Conteúdo não confere: o julgado existe, mas trata de outra coisa.
- Não foi possível conferir: fora da base. Isso não quer dizer que não existe. Indique onde o advogado pode conferir (site do tribunal).
- Número inválido: dígito verificador errado.

Nunca escreva "inexistente", "falsa" ou "inventada" sobre citação que só não foi encontrada. Um falso positivo põe em dúvida um colega e a ferramenta.

Feche com a contagem por resultado e a lista do que o advogado precisa conferir à mão.

## Limites

A base cobre a legislação federal e os julgados já carregados do STJ, TJDFT, TJRJ e TJAM. Outros tribunais saem como "não foi possível conferir". Doutrina não é conferida.
