# texto-sem-cara-de-ia

Revisa peça, parecer, contrato, e-mail ou post jurídico escrito com cara de IA ou com rebuscamento demais. Devolve o texto reescrito e uma lista curta do que mudou.

Corta rodeio ("cumpre salientar", "vale ressaltar"), palavra arcaica onde há palavra comum, tríade forçada, frase de efeito e negrito de enfeite. Não mexe em número de processo, artigo de lei, valor, data, nome, citação literal nem na estrutura da peça. Quando falta um dado, marca [conferir] em vez de inventar.

Não precisa de conta nem de conector pago.

## O que tem

- `skills/revisar-texto/SKILL.md`: as regras e o formato da resposta.
- `skills/revisar-texto/scripts/conferir.py`: compara o texto original com o revisado e aponta número, artigo, valor ou data que sumiu ou apareceu, e expressão que deveria ter saído (Python 3, sem dependências).
- `tests/`: `python3 -m unittest discover -s tests`.

## Limites

A revisão é de forma. A tese, a prova e o prazo continuam sendo do advogado responsável, que confere o texto antes de protocolar ou enviar.
