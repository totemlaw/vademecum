---
name: checar-publicidade-oab
description: Confere um site, post, anúncio, cartão, vídeo ou material de escritório de advocacia contra o Provimento 205/2021 da OAB e o Código de Ética (arts. 39 a 47). Devolve cada ponto como ok, atenção ou fora, com o dispositivo e o texto sugerido para corrigir. Use antes de publicar ou ao revisar o que já está no ar.
---

# Checar publicidade da advocacia

1. Pegue o material. Se vier um endereço, leia a página inicial e as páginas ligadas no menu (sobre, equipe, serviços, contato). Se vier imagem ou vídeo, descreva o texto e os elementos visuais antes de avaliar.
2. Rode a varredura no texto: `python3 scripts/varrer_termos.py arquivo.html` (ou `-` para ler da entrada padrão). Ela aponta trechos candidatos e diz se achou número de inscrição na OAB. A varredura não decide nada.
3. Leia o material inteiro com o `checklist.md` ao lado. Para cada item que se aplica, classifique:
   - **ok**: está dentro da regra.
   - **atenção**: depende de prova ou de contexto (título de especialista, anuário, foto de audiência).
   - **fora**: contraria a regra.
4. Separe o que é publicidade do que é conteúdo técnico. Valores em reais num guia jurídico, por exemplo, não são preço de serviço. Honorários citados como etapa do atendimento ("a proposta traz escopo, prazo e honorários") não são chamariz.
5. Para cada **fora** e **atenção**, sugira um texto substituto curto e sóbrio.

## Saída

- Primeira linha: quantos itens estão fora e quantos pedem atenção.
- Uma tabela com código, trecho, resultado, dispositivo e sugestão. Só entram os itens fora e em atenção.
- Uma linha com o que está ok e vale manter (por exemplo, aviso de atendimento por IA na primeira mensagem).

## Limites

- Confere as regras nacionais. Regras da Seccional e orientações do Comitê Regulador do Marketing Jurídico não entram.
- O checklist foi conferido em 14/12/2026 com o texto do Provimento 205/2021 publicado em oab.org.br. Se for citar numa manifestação formal, confira a redação na fonte.
- O resultado é uma triagem. A decisão de publicar é do advogado responsável.
