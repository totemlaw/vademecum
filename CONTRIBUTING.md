# Como incluir um item no Vade Mecum TOTEM

Qualquer pessoa pode propor um plugin, skill, workflow ou conector por pull request.

## Para listar um item de terceiros

Abra um pull request que acrescente uma entrada em `catalogo.json` com nome, link, tipo, categoria, licença e uma descrição de uma linha. Entra com a etiqueta "Código aberto".

## Para receber a etiqueta "Testado por nós"

Inclua o código na pasta `plugins` ou `conectores` e responda no pull request:

1. A licença é aberta e compatível com Apache 2.0?
2. Funciona sem chave paga? Se precisa de chave gratuita, o README diz onde tirar?
3. Usa só fontes que permitem esse uso? (Algumas bases de dados públicos dos tribunais, por exemplo, vedam uso comercial.)
4. Deixa de fora busca de pessoas físicas por CPF e qualquer dado sensível?
5. Diz com clareza o que não cobre?
6. Tem pelo menos um teste que roda sem rede?

Nós revisamos, rodamos os testes e, se estiver tudo certo, marcamos como "Testado por nós".

## O que não entra

Itens que buscam pessoas por CPF, que raspam sites contra os termos de uso, que exigem API paga ou que prometem resultado jurídico.
