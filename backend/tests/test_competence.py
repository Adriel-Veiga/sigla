from datetime import date

import pytest

from app.domain.competence import (
    add_months,
    current_competence,
    default_due_date,
    is_valid_competence,
    next_competence,
)


def test_current_competence_uses_reference_date():
    assert current_competence(date(2026, 12, 14)) == "2026-12"
    assert current_competence(date(2026, 1, 1)) == "2026-01"


def test_next_competence_rolls_over_the_year():
    assert next_competence("2026-12") == "2027-01"
    assert next_competence("2026-06") == "2026-07"


def test_add_months_supports_negative_offsets():
    assert add_months("2026-01", -1) == "2025-12"
    assert add_months("2026-03", -5) == "2025-10"


def test_default_due_date_is_the_ten_th_of_the_following_month():
    assert default_due_date("2026-12") == date(2027, 1, 10)
    assert default_due_date("2026-05") == date(2026, 6, 10)


@pytest.mark.parametrize("value", ["2026-01", "2026-12", "1999-07"])
def test_valid_competences(value):
    assert is_valid_competence(value) is True


@pytest.mark.parametrize("value", ["2026-13", "2026-00", "26-01", "2026-1", "", "abc"])
def test_invalid_competences(value):
    assert is_valid_competence(value) is False
