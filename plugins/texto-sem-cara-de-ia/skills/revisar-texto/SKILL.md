---
name: revisar-texto
description: Revisa peça processual, parecer, contrato, e-mail ou post jurídico em português e tira a cara de texto de IA e o rebuscamento. Põe a afirmação na frente, corta rodeio, palavra arcaica, tríade forçada e frase de efeito, e mantém intactos termos técnicos, números de processo, artigos, valores, datas, nomes, citações literais e a estrutura da peça. Devolve o texto reescrito e uma lista curta do que mudou. Use quando o advogado disser "tira a cara de IA", "deixa mais direto", "revisa a redação", "está enrolado" ou colar um texto para melhorar a escrita.
---

# Revisar texto jurídico sem cara de IA

O alvo é o texto que soa fluente e não diz nada de pronto: anuncia o que vai dizer, enfeita, repete e infla. O leitor (juiz, cliente, sócio, contraparte) precisa achar a afirmação, o fundamento e o que fazer com ela na primeira leitura.

## Antes de começar

1. Identifique o gênero (peça, parecer, contrato, e-mail, post) e quem vai ler. Isso define o registro. Peça continua formal. E-mail ao cliente pode ser simples e cordial. Post pode ser curto.
2. Se o texto tiver mais de uma versão ou trecho marcado, revise só o que o usuário indicou.
3. Separe mentalmente o que é intocável (lista abaixo) antes de reescrever qualquer frase.

## O que nunca muda

- Termos técnicos e processuais que o autor usou, inclusive os que esta skill evita no próprio texto. Se o termo é o correto no processo, ele fica como está.
- Número de processo, artigo, parágrafo, inciso, lei, súmula, tema, valor, percentual, data, prazo, nome de pessoa, empresa, órgão e tribunal.
- Citação literal entre aspas, de lei, decisão ou documento. Não se "melhora" texto alheio citado.
- Estrutura da peça: endereçamento, qualificação, fatos, fundamentos, requerimentos finais, fecho, local, data e assinatura. Títulos de seção ficam, com a formatação que o autor deu.
- Formas de tratamento e fórmulas que a praxe exige no lugar onde aparecem (endereçamento, vocativo ao tribunal, fecho).
- Ressalvas jurídicas verdadeiras. "Salvo prova em contrário" e "se confirmada a data da notificação" são condições, não enrolação.

Nunca invente fato, citação, jurisprudência, número ou data. Se a frase só se sustenta com um dado que não está no texto, mantenha a frase sem o dado e marque `[conferir]` no ponto exato.

## O que sai

**Rodeio e anúncio.** A frase começa pelo que afirma. Saem aberturas como "cumpre salientar que", "insta destacar que", "vale ressaltar que", "importante frisar que", "nesse sentido", "diante do exposto, depreende-se que" quando não ligam nada, "data venia" sem discordância real de alguém. "Cumpre salientar que o contrato foi rescindido em 10/03/2026" vira "O contrato foi rescindido em 10/03/2026".

**Palavra rebuscada ou arcaica quando há palavra comum.** "Consoante" por "conforme" ou "segundo"; "destarte" e "dessarte" por "assim" ou "por isso"; "outrossim" por "também" ou "além disso"; "hodiernamente" por "hoje"; "mister se faz" por "é preciso"; "in casu" por "no caso"; "colenda" e "egrégio" só no endereçamento ou vocativo em que a praxe pede. Latim técnico com sentido próprio (ex.: "ultra petita", "ad cautelam") fica.

**Importância inflada.** Corte adjetivo que só eleva ("de suma importância", "absolutamente imprescindível", "flagrantemente", "inequivocamente" sem prova logo depois) e substantivo vazio ("cenário", "panorama", "robusto", "crucial", "fundamental" como enfeite).

**Tríade forçada.** Três adjetivos ou três substantivos em fila para dar ritmo ("clara, evidente e incontestável"). Fique com o que tem conteúdo, em geral um. Adjetivo com efeito jurídico ("temerária", "protelatória", "de má-fé", "abusiva", "nula") é alegação, não enfeite: fica, mesmo dentro de uma tríade.

**"Não apenas X, mas também Y" vazio.** Se X e Y são duas afirmações reais, diga as duas em frases diretas. Se é só ênfase, corte.

**Frase de efeito no fim do parágrafo.** A última frase que resume o parágrafo em tom de slogan ("A verdade é uma só.", "Trata-se de medida de justiça.") sai, salvo se trouxer conteúdo novo.

**Travessão como conector.** O traço longo usado para encaixar ou anunciar vira vírgula, ponto, dois-pontos ou parênteses. Dentro de citação literal, fica.

**Negrito decorativo.** Negrito no meio do parágrafo para dar ênfase sai. Fica o negrito de título de seção e o que o autor usa para destacar um único ponto decisivo (por exemplo, o prazo).

**Repetição.** O mesmo argumento dito duas vezes em palavras diferentes vira uma vez. Conclusão que só repete o parágrafo anterior sai.

## Calibragem

- Não deixe o texto seco ou informal demais. Peça continua peça. O objetivo é precisão, não coloquialismo.
- Um travessão, um adjetivo forte ou um paralelismo isolado não são problema. O sinal é o padrão repetido.
- Cortar a oração errada pode tirar a ressalva que tornava a frase verdadeira. Antes de apagar, confira se ela limitava o alcance da afirmação.
- Em e-mail ao cliente, explique em poucas palavras o termo técnico que o cliente talvez não conheça, sem trocar o termo.
- Não mude a tese, a ordem dos argumentos nem o que se requer. Se achar um problema de substância, aponte na lista de mudanças como observação, sem alterar o texto.

## Formato da resposta

1. O texto reescrito, completo, pronto para copiar. Sem introdução antes dele.
2. Uma linha em branco e o título **O que mudou**, com no máximo 8 itens curtos, do mais relevante para o menos. Cada item diz o trecho original (curto) e o que entrou no lugar, ou agrupa um padrão ("tirei 4 aberturas do tipo 'cumpre salientar'").
3. Se houver `[conferir]`, um item final dizendo o que falta e onde.

Não explique o método, não dê nota ao texto e não repita o texto original.

## Conferência antes de entregar

Se puder rodar Python, salve o original e o revisado em arquivos e rode:

```
python3 scripts/conferir.py original.txt revisado.txt
```

O script lista número, artigo, valor ou data que sumiu ou apareceu, e as expressões desta lista que ficaram no revisado. Corrija o que ele apontar antes de responder. Sem Python, faça a mesma conferência lendo os dois textos lado a lado.
