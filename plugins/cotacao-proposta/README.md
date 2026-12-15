# cotacao-proposta

Calcula honorários pela tabela do próprio escritório e monta a proposta. A faixa sobe pelo porte do documento (páginas e valor envolvido). Urgência, idioma estrangeiro e rodadas extras entram quando a tabela prevê.

## O que tem

- `skills/cotar-e-propor/SKILL.md`: o passo a passo.
- `skills/cotar-e-propor/tabela-modelo.json`: modelo da tabela, com valores fictícios.
- `skills/cotar-e-propor/scripts/cotar.py`: cálculo e proposta (Python 3, sem dependências). Gera Markdown e HTML que imprime em PDF.
- `tests/`: `python3 -m unittest discover -s tests`.
