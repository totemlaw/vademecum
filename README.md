# Vade Mecum TOTEM

Plugins, workflows e conectores jurídicos brasileiros para o seu agente de IA. Tudo grátis e de código aberto.

Para advogados, o caminho mais simples é a página do Vade Mecum TOTEM, no site da TOTEM Arena: https://totemlaw.ai/vademecum. A Arena está em beta, só por convite. Para solicitar, use o botão "Solicitar convite" nessa página ou escreva para atendimento@totemlaw.ai.

Funciona no Claude Code e no Claude Cowork como marketplace de plugins. As skills seguem o formato SKILL.md, que o ChatGPT e o Codex também leem.

## Instalar

No Claude Code:

```
/plugin marketplace add totemlaw/vademecum
/plugin install verificador-citacoes@vademecum
```

Os outros plugins instalam do mesmo jeito, trocando o nome: `dados-publicos-brasil`, `publicidade-oab`, `conflito-de-interesse`, `cotacao-proposta` e `contrato-honorarios-ia`.

Para usar só o conector de dados abertos em outro agente MCP:

```
uvx --from "git+https://github.com/totemlaw/vademecum#subdirectory=conectores/totem-dados-abertos" totem-dados-abertos
```

## O que tem na loja

| Item | O que faz |
|---|---|
| verificador-citacoes | Confere se as leis, súmulas e processos citados numa peça existem e dizem o que a peça afirma. Nunca chama uma citação de "inexistente": diz o que conferiu e o que não conseguiu conferir. |
| dados-publicos-brasil | Calcula prazo processual (CPC, feriados nacionais e estaduais, recesso), atualiza valores pela Lei 14.905/2024, consulta a situação cadastral do CNPJ e sanções (CEIS e CNEP), busca licitações no PNCP e acompanha projetos de lei da Câmara. |
| workflows-totem | 144 workflows jurídicos em 17 áreas (contratos, societário, contencioso, arbitragem, imobiliário, trabalhista e outras), 15 que revisam vários documentos e devolvem tabela e 129 assistentes. Use pelo conector `https://mcp.totemlaw.ai/mcp`. Lista na pasta `workflows`. |
| minutas-padrao | 114 minutas-padrão em Word, em 11 áreas (contratos, societário e M&A, startups, imobiliário, tecnologia, serviços e outras), com campos para preencher. O agente preenche a minuta pelo conector `https://mcp.totemlaw.ai/mcp`. Não há download dos arquivos. |
| totem-dados-abertos | O conector MCP por trás desses plugins, com 8 ferramentas. |
| publicidade-oab | Confere site, post, anúncio ou material do escritório contra o Provimento 205/2021 e o Código de Ética da OAB. Cada ponto sai como ok, atenção ou fora, com o dispositivo e um texto para corrigir. |
| conflito-de-interesse | Antes de aceitar uma demanda, compara o solicitante e a outra parte com a lista de clientes, ex-clientes e partes contrárias do escritório. A lista fica no computador do escritório. |
| cotacao-proposta | Calcula os honorários pela tabela do próprio escritório e monta a proposta pronta para enviar. |
| contrato-honorarios-ia | Monta o contrato de honorários com a cláusula de uso de IA da Recomendação CFOAB nº 001/2024 e registra o aceite do cliente com código de verificação. |
| Placar "IA inventou, tribunal puniu" | Decisões brasileiras que apontaram citações inventadas por IA, cada uma com a fonte. Veja a pasta `placar`. |

## Produtos TOTEM

| Produto | Como usar |
|---|---|
| TOTEM Radar | Due diligence de empresa e pessoa: sócios, processos judiciais, protestos, dívida ativa e mídia negativa. Disponível agora, pago. Acesse em https://totemlaw.ai/radar. |
| TOTEM Arena | Simulação de audiência e sentença com perfil do juiz. Beta fechado, só por convite. Solicite o seu em https://totemlaw.ai/vademecum ou pelo atendimento@totemlaw.ai. |

## Parceiro pago

| Item | Como usar |
|---|---|
| Jurisprudência Fundamenta IA | Busca de jurisprudência dos tribunais, inclusive os que ficam fora da base grátis. Pago, com conta própria na Fundamenta IA, que cobra direto de quem usa. Crie a sua em {{LINK_FUNDAMENTA}}. |

O arquivo `catalogo.json` lista também conectores e skills de terceiros, com licença e avisos. O selo "testado" quer dizer que a TOTEM rodou o item. O selo "listado" quer dizer que conferimos a licença, não o funcionamento.

## Limites

O cálculo de prazo considera feriados nacionais, dias sem expediente forense (Carnaval, Sexta-feira Santa, Corpus Christi, 8/12), o recesso do art. 220 do CPC e, com o parâmetro `uf`, os feriados estaduais confirmados em calendário de tribunal ou em várias fontes (lista e fontes em `conectores/totem-dados-abertos/src/totem_dados_abertos/feriados_estaduais.py`). O Acre fica fora porque transfere as datas a cada ano. Feriados municipais, pontos facultativos e suspensões do tribunal entram pelo parâmetro `feriados_extras`. Confira sempre no calendário do tribunal.

A consulta grátis de CNPJ mostra só a situação cadastral (razão social, nome fantasia, situação, CNAE principal, município, UF e data de abertura). Quadro societário, sócios e capital social estão no TOTEM Radar (https://totemlaw.ai/radar), que é pago.

A correção monetária usa as séries do Banco Central. Confira o resultado na Calculadora do Cidadão antes de usar numa peça.

Nenhum item desta loja substitui a revisão de um advogado.

## Contribuir

Veja `CONTRIBUTING.md`. Terceiros podem incluir itens por pull request.

## Licença

Código sob Apache 2.0 (veja `LICENSE` e `NOTICE`). Os dados do placar estão sob CC BY 4.0.
