# Vade Mecum TOTEM

Ferramentas jurídicas gratuitas, projetos de código aberto e recursos para a sua IA: plugins, workflows e conectores para o direito brasileiro.

Para advogados, o caminho mais simples é a página do Vade Mecum TOTEM, no site da TOTEM Arena: https://totemlaw.ai/vademecum?utm_source=plugin&utm_campaign=lancamento. A Arena está em beta, só por convite. Para solicitar, use o botão "Solicitar convite" nessa página ou escreva para atendimento@totemlaw.ai.

Funciona no Claude Code e no Claude Cowork como marketplace de plugins. As skills seguem o formato SKILL.md, que o ChatGPT e o Codex também leem.

## Instalar

No Claude Code:

```
/plugin marketplace add totemlaw/vademecum
/plugin install verificador-citacoes@vademecum
```

Os outros plugins instalam do mesmo jeito, trocando o nome: `dados-publicos-brasil`, `publicidade-oab`, `conflito-de-interesse`, `cotacao-proposta`, `contrato-honorarios-ia`, `timesheet` e `texto-sem-cara-de-ia`.

Para usar só o conector de dados abertos em outro agente MCP:

```
uvx --from "git+https://github.com/totemlaw/vademecum#subdirectory=conectores/totem-dados-abertos" totem-dados-abertos
```

## O que tem na loja

| Item | O que faz |
|---|---|
| verificador-citacoes | Confere se as leis, súmulas e processos citados numa peça existem e dizem o que a peça afirma. Nunca chama uma citação de "inexistente": diz o que conferiu e o que não conseguiu conferir. |
| dados-publicos-brasil | Calcula prazo processual (CPC, feriados nacionais e estaduais, recesso), atualiza valores pela Lei 14.905/2024, consulta a situação cadastral do CNPJ e sanções (CEIS e CNEP), busca licitações no PNCP e acompanha projetos de lei da Câmara. |
| workflows-totem | 144 workflows jurídicos em 5 áreas (Contencioso 51, Consultivo e contratos 48, Societário 26, Imobiliário 17, Gestão do escritório 2), 15 que revisam vários documentos e devolvem tabela e 129 assistentes. Use pelo conector `https://mcp.totemlaw.ai/mcp`. Lista na pasta `workflows`. |
| minutas-padrao | 114 minutas-padrão em Word, em 4 áreas (Societário 50, Consultivo e contratos 48, Imobiliário 13, Contencioso 3), com campos para preencher. O agente preenche a minuta pelo conector `https://mcp.totemlaw.ai/mcp`. Não há download dos arquivos. |
| totem-dados-abertos | O conector MCP por trás desses plugins, com 8 ferramentas. |
| publicidade-oab | Confere site, post, anúncio ou material do escritório contra o Provimento 205/2021 e o Código de Ética da OAB. Cada ponto sai como ok, atenção ou fora, com o dispositivo e um texto para corrigir. |
| conflito-de-interesse | Antes de aceitar uma demanda, compara o solicitante e a outra parte com a lista de clientes, ex-clientes e partes contrárias do escritório. A lista fica no computador do escritório. |
| cotacao-proposta | Calcula os honorários pela tabela do próprio escritório e monta a proposta pronta para enviar. |
| contrato-honorarios-ia | Monta o contrato de honorários com a cláusula de uso de IA da Recomendação CFOAB nº 001/2024 e registra o aceite do cliente com código de verificação. |
| timesheet | Monta o timesheet do dia ou da semana a partir da agenda e dos e-mails: horas por cliente e por caso, numa planilha CSV para importar no sistema do escritório. Não inventa horas e marca como "a confirmar" o que estiver em dúvida. |
| texto-sem-cara-de-ia | Reescreve peça, parecer, contrato, e-mail ou post sem rodeio, rebuscamento ou frase inflada, e não mexe em número, artigo, valor, data nem citação. Devolve o texto e a lista do que mudou. |
| Monte a sua ferramenta | 7 frases para o Claude montar ferramentas de escritório que abrem no navegador, sem login: CRM de leads, painel de prazos, contrato de honorários e procuração, controle de honorários, ata da primeira consulta, calculadora de atualização e organizador da pasta do cliente. Veja a pasta `ferramentas`. |
| Observatório da IA na Justiça | 92 decisões de tribunais brasileiros que apontaram citação inexistente numa peça, cada uma com a fonte. Veja a pasta `placar`. |

## Produtos TOTEM

| Produto | Como usar |
|---|---|
| TOTEM Radar | Due diligence de empresa e pessoa: sócios, processos judiciais, protestos, dívida ativa e mídia negativa. Mais de 1.000 due diligences já feitas. Disponível agora, pago. Acesse em https://totemlaw.ai/radar. |
| TOTEM Arena | Simulação de audiência e sentença com perfil do juiz. Beta fechado, só por convite. Solicite o seu em https://totemlaw.ai/vademecum?utm_source=plugin&utm_campaign=lancamento ou pelo atendimento@totemlaw.ai. |

O arquivo `catalogo.json` lista também conectores e skills de terceiros, com licença e avisos. A etiqueta "Testado por nós" quer dizer que nós rodamos e testamos o item. A etiqueta "Código aberto" quer dizer que conferimos a licença, não o funcionamento.

## Limites

O cálculo de prazo considera feriados nacionais, dias sem expediente forense (Carnaval, Sexta-feira Santa, Corpus Christi, 8/12), o recesso do art. 220 do CPC e, com o parâmetro `uf`, os feriados estaduais confirmados em calendário de tribunal ou em várias fontes (lista e fontes em `conectores/totem-dados-abertos/src/totem_dados_abertos/feriados_estaduais.py`). O Acre fica fora porque transfere as datas a cada ano. Feriados municipais, pontos facultativos e suspensões do tribunal entram pelo parâmetro `feriados_extras`. Confira sempre no calendário do tribunal.

A consulta grátis de CNPJ mostra só a situação cadastral (razão social, nome fantasia, situação, CNAE principal, município, UF e data de abertura). Quadro societário, sócios e capital social estão no TOTEM Radar (https://totemlaw.ai/radar), que é pago.

A correção monetária usa as séries do Banco Central. Confira o resultado na Calculadora do Cidadão antes de usar numa peça.

Nenhum item desta loja substitui a revisão de um advogado.

## Contribuir

Veja `CONTRIBUTING.md`. Terceiros podem incluir itens por pull request.

## Licença

Código sob Apache 2.0 (veja `LICENSE` e `NOTICE`). Os dados do Observatório da IA na Justiça estão sob CC BY 4.0. As minutas-padrão e os workflows servidos pelo conector TOTEM não têm licença aberta e não estão neste repositório. Você pode usar e adaptar as minutas no seu próprio trabalho jurídico, sem custo, pelo conector. Não é permitido revender nem redistribuir as minutas, no todo ou em parte. A marca TOTEM não está licenciada. Itens de terceiros seguem a licença de cada projeto, indicada no `catalogo.json`.
