import re
from datetime import date

COMPETENCE_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")

# Premissa de negócio do MVP: a NF do mês é paga até o dia 10 do mês seguinte.
# O valor fica aqui (e não espalhado no código) para ser ajustado quando o
# contrato tiver prazo próprio.
DEFAULT_PAYMENT_DUE_DAY = 10


def is_valid_competence(value: str) -> bool:
    return bool(COMPETENCE_PATTERN.match(value))


def current_competence(today: date | None = None) -> str:
    reference = today or date.today()
    return f"{reference.year:04d}-{reference.month:02d}"


def add_months(competence: str, months: int) -> str:
    year, month = (int(part) for part in competence.split("-"))
    index = year * 12 + (month - 1) + months
    return f"{index // 12:04d}-{index % 12 + 1:02d}"


def next_competence(competence: str) -> str:
    return add_months(competence, 1)


def default_due_date(competence: str) -> date:
    due_competence = add_months(competence, 1)
    year, month = (int(part) for part in due_competence.split("-"))
    return date(year, month, DEFAULT_PAYMENT_DUE_DAY)
