# Monte a sua ferramenta

Sete ferramentas de escritório que o Claude monta para você a partir de uma frase. Copie a frase, cole no Claude e receba um arquivo HTML que abre no navegador do seu computador, sem login e sem mensalidade.

Os dados ficam no navegador em que você abriu o arquivo. Use o botão de backup com frequência e não use em computador compartilhado. As ferramentas ajudam na rotina e não substituem a conferência do advogado: o prazo oficial é o do tribunal, o cálculo oficial é o da tabela do tribunal e o contrato gerado é um modelo a revisar.

Testamos as 7 frases em 16/12/2026: geramos cada ferramenta e conferimos que ela carrega, guarda os dados, faz o backup e cumpre o que promete. Cada geração do Claude sai um pouco diferente, então confira a sua antes de usar com cliente.

## 1. CRM de leads

Acompanhe cada contato até virar contrato, com aviso de quem está parado e botão do WhatsApp.

Peça ao Claude:

```
Crie um arquivo HTML único, em português, para eu baixar e abrir no navegador do meu computador, sem login. Guarde os dados no próprio navegador e inclua botões para exportar e importar um backup em JSON. Quero um CRM de leads do meu escritório. Cada lead tem nome, telefone, área do caso, origem e data do último contato. Mostre um funil em colunas (Primeiro contato, Consulta marcada, Proposta enviada, Contrato fechado e Perdido) e deixe mover o lead entre elas por um seletor de etapa em cada lead, que funcione também no celular (arrastar pode ser um extra). Guarde a data em que o lead entrou na etapa atual e destaque o lead que está há mais de 7 dias na mesma etapa. Ponha em cada lead um botão que abre o WhatsApp no endereço wa.me, com o número só em dígitos e com 55 na frente quando faltar.
```

## 2. Painel de prazos

Conta os dias úteis com feriados e recesso e separa o que venceu, o que vence hoje e o que vence na semana.

Peça ao Claude:

```
Crie um arquivo HTML único, em português, para eu baixar e abrir no navegador do meu computador, sem login. Guarde os dados no próprio navegador e inclua botões para exportar e importar um backup em JSON. Quero um painel de prazos processuais. Para cada prazo, cadastro o número do processo, o cliente, a providência, a data da intimação e a quantidade de dias. Conte em dias úteis: exclua o dia da intimação, comece no primeiro dia útil seguinte e pule sábados, domingos, os feriados nacionais (1/1, 21/4, 1/5, 7/9, 12/10, 2/11, 15/11, 20/11, 25/12 e a Sexta-feira Santa, calculada para qualquer ano) e o recesso de 20 de dezembro a 20 de janeiro. Deixe eu cadastrar feriados locais e dias de suspensão, como o Carnaval. Separe em Vencidos, Vencem hoje e Próximos 7 dias, e mostre um calendário do mês com os vencimentos. Avise na tela que a contagem é uma ajuda e que o prazo oficial é o do tribunal.
```

## 3. Contrato de honorários e procuração

Preencha um formulário e saem o contrato e a procuração prontos para revisar e assinar.

Peça ao Claude:

```
Crie um arquivo HTML único, em português, para eu baixar e abrir no navegador do meu computador, sem login. Guarde os dados no próprio navegador e inclua botões para exportar e importar um backup em JSON. Quero um gerador de contrato de honorários advocatícios e de procuração ad judicia. Um formulário pede os dados do cliente e do advogado (nome, CPF ou CNPJ, endereço e OAB; se o cliente for empresa, também nome e CPF de quem assina por ela; se o advogado for de sociedade, nome e registro dela), o objeto do serviço, a comarca do foro e a forma dos honorários (valor fixo, parcelas, percentual de êxito ou fixo mais êxito; no êxito, peça a base de cálculo e quando ele é devido). Na procuração, deixe eu marcar quais poderes especiais incluir, todos desmarcados no início. Escreva valores e percentuais também por extenso. Gere os dois documentos prontos para imprimir ou salvar em PDF, com espaço para assinatura. No topo da tela, avise que é um modelo e que o advogado revisa antes de usar.
```

## 4. Controle de honorários

Parcelas, êxito e despesas de cada cliente, com o atraso em destaque e a cobrança pronta no WhatsApp.

Peça ao Claude:

```
Crie um arquivo HTML único, em português, para eu baixar e abrir no navegador do meu computador, sem login. Guarde os dados no próprio navegador e inclua botões para exportar e importar um backup em JSON. Quero controlar os honorários de cada cliente. Para cada contrato, registro o valor, as parcelas com vencimento, o percentual de êxito e as despesas adiantadas. Marque as parcelas pagas, destaque as atrasadas e mostre o total a receber no mês. Em cada parcela atrasada, ponha um botão que abre o WhatsApp do cliente com uma mensagem educada de cobrança, já com o valor e o vencimento. No total do mês, conte só as parcelas em aberto que vencem no mês e mostre o atraso à parte. No link do WhatsApp, use o número só com dígitos e com 55 na frente.
```

## 5. Ata da primeira consulta

Roteiro de perguntas por tipo de caso e ata pronta para imprimir. Transcrição só com o consentimento do cliente.

Peça ao Claude:

```
Crie um arquivo HTML único, em português, para eu baixar e abrir no navegador do meu computador, sem login. Guarde os dados no próprio navegador e inclua botões para exportar e importar um backup em JSON. Quero um roteiro para a primeira consulta. Escolho o tipo de caso (trabalhista, família, consumidor, cível ou empresarial) e aparecem as perguntas certas, com campo para a resposta. Se eu quiser transcrever a conversa pelo microfone, mostre antes um termo de consentimento que o cliente precisa aceitar, avise que o reconhecimento de voz do navegador pode enviar o áudio ao provedor do navegador, e não guarde o áudio, só o texto. No fim, gere a ata com os fatos, os documentos solicitados e os próximos passos, pronta para imprimir. Na ata, deixe claro que os fatos são o relato do cliente e que a transcrição automática pode ter erros e deve ser revisada, e registre a data e a hora do consentimento. Avise na tela que os dados do cliente ficam neste navegador, sem senha, e que não se deve usar em computador compartilhado.
```

## 6. Calculadora de atualização

Correção, juros e a multa e os honorários do art. 523 do CPC, com a memória mês a mês. O resultado é uma estimativa.

Peça ao Claude:

```
Crie um arquivo HTML único, em português, para eu baixar e abrir no navegador do meu computador, sem login. Guarde os dados no próprio navegador e inclua botões para exportar e importar um backup em JSON. Quero uma calculadora de atualização para cumprimento de sentença. Informo o valor principal, a data de início da correção, a data de início dos juros e a data final. Deixe eu colar a tabela do índice de correção e a taxa de juros de cada mês, porque uso a tabela oficial do tribunal. Aceite a colagem direto da planilha ou do site do tribunal: mês como 01/2026, jan/2026 ou janeiro/2026, separado por ponto e vírgula, tabulação ou espaço, com ou sem %, ignorando linhas de cabeçalho. Deixe eu escolher se a tabela do índice é a variação mensal em % ou o fator acumulado (como a tabela prática do TJSP); no fator acumulado, corrija pelo fator do mês final dividido pelo fator do mês de início. Conte meses cheios, sem pro rata; na variação mensal, aplique cada mês do mês de início ao mês final, inclusive, e diga essa regra na tela. Quando a taxa de juros do mês for negativa, considere zero. Calcule mês a mês, com juros simples (soma das taxas mensais) sobre o valor corrigido, e mostre a memória de cálculo em tabela. Se eu marcar, some a multa de 10% e os honorários de 10% do art. 523, § 1º, do CPC sobre o valor atualizado. Mostre na tela que o resultado é uma estimativa a conferir com a tabela do tribunal, e deixe exportar a memória em CSV que abra no Excel em português.
```

## 7. Organizador da pasta do cliente

Lista de documentos por tipo de caso, nome padrão para cada arquivo e mensagem que pede só o que falta.

Peça ao Claude:

```
Crie um arquivo HTML único, em português, para eu baixar e abrir no navegador do meu computador, sem login. Guarde os dados no próprio navegador e inclua botões para exportar e importar um backup em JSON. Quero organizar os documentos de cada cliente. Cadastro o nome e o WhatsApp do cliente, escolho o tipo de caso (trabalhista, previdenciário, família, consumidor ou inventário) e aparece a lista de documentos necessários, para eu marcar o que já recebi e incluir ou tirar itens. Não inclua senhas na lista. Sugira o nome de cada arquivo no formato AAAA-MM-DD_Cliente_Documento, com a data em que recebi o documento, sem acentos nem espaços. Gere uma mensagem educada para o WhatsApp do cliente pedindo só o que ainda falta, com um botão que abre a conversa com o número dele.
```
