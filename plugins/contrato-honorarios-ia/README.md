# contrato-honorarios-ia

Monta o contrato de honorários a partir da proposta aceita, com cláusula de uso de inteligência artificial alinhada à Recomendação CFOAB nº 001/2024, e registra o aceite do cliente com código de verificação (SHA-256).

## O que vem
- `skills/montar-contrato/contrato-modelo.md`: modelo genérico, para o advogado revisar antes do primeiro uso.
- `skills/montar-contrato/dados-exemplo.json`: campos de exemplo, todos fictícios.
- `skills/montar-contrato/scripts/contrato.py`: `montar` (gera .md, .html e registro) e `aceite` (confere o texto e grava o aceite).

## Custo
Nenhum. O aceite pode ser feito na ferramenta de assinatura que o escritório já usa ou por resposta escrita do cliente.

## Testes
`python3 -m unittest discover -s tests`
