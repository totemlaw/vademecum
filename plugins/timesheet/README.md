# timesheet

Monta o timesheet a partir da agenda e dos e-mails do advogado. O Claude lê o período escolhido pelos conectores que a pessoa já tem (Google Agenda, Gmail, Outlook), separa as horas por cliente e por caso e devolve uma planilha CSV.

Peça ao Claude: "Monte meu timesheet de hoje a partir da agenda e dos e-mails."

## O que tem

- `skills/montar-timesheet/SKILL.md`: o passo a passo.
- `skills/montar-timesheet/modelo-timesheet.csv`: as colunas da planilha, com uma linha de exemplo fictícia.
- `skills/montar-timesheet/scripts/conferir.py`: confere a planilha, soma as horas por cliente e caso e lista o que está "a confirmar" (Python 3, sem dependências).
- `tests/`: `python3 -m unittest discover -s tests`.

## Precisa de

Um conector de agenda e, se quiser, um de e-mail. Sem agenda conectada, o Claude pede que a pessoa cole a lista de compromissos.

## Limites

- O Claude não inventa horas. Compromisso sem horário, e-mail sem tempo informado ou cliente incerto vão como "a confirmar".
- A planilha não vai para nenhum sistema sozinha. Quem importa no Legal One, Astrea, ADVBOX ou outro é o escritório, depois de revisar.
- O nome das colunas pode precisar de ajuste ao modelo de importação de cada sistema.
