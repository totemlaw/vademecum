# conflito-de-interesse

Antes de aceitar uma demanda, compara o solicitante e a outra parte com a lista de clientes ativos, ex-clientes e partes contrárias do escritório. Devolve liberado, análise ou bloqueado, o motivo para o advogado e uma mensagem neutra para o cliente.

A lista é um CSV do escritório e fica no computador dele. O plugin não traz lista nenhuma e não envia a lista para lugar algum.

## O que tem

- `skills/checar-conflito/SKILL.md`: o passo a passo.
- `skills/checar-conflito/scripts/conflito.py`: a checagem (Python 3, sem dependências).
- `skills/checar-conflito/modelo-lista.csv`: modelo da lista.
- `tests/`: 16 casos de referência com dados fictícios. `python3 -m unittest discover -s tests`.

## Grupo econômico

A mesma raiz de CNPJ é checada de graça. Sócios e empresas ligadas vêm do TOTEM Radar, que é pago e só roda com o ok do advogado.
