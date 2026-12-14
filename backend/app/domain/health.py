from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from app.domain.cycle_steps import STEP_ORDER, StepStatus

DUE_SOON_DAYS = 5


class HealthLevel(StrEnum):
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    RED = "RED"


class Severity(StrEnum):
    WARNING = "WARNING"
    BLOCKING = "BLOCKING"


@dataclass(frozen=True)
class HealthReason:
    code: str
    severity: Severity
    message: str


@dataclass(frozen=True)
class CycleSnapshot:
    due_date: date
    step_statuses: tuple[StepStatus, ...]
    nf_protocol_pending: bool
    performance_form_done: bool
    sms_required: bool
    sms_compliance_ok: bool | None


@dataclass(frozen=True)
class TeamSnapshot:
    expected_headcount: int
    allocated_headcount: int
    employees_with_pending_documents: int


def _count_label(count: int, singular: str, plural: str) -> str:
    return f"{count} {singular if count == 1 else plural}"


def evaluate_contract_health(
    cycle: CycleSnapshot | None,
    team: TeamSnapshot | None,
    today: date,
) -> tuple[HealthLevel, list[HealthReason]]:
    reasons: list[HealthReason] = []

    if cycle is None:
        reasons.append(
            HealthReason(
                "CYCLE_MISSING",
                Severity.WARNING,
                "Ciclo de medição não iniciado para a competência atual.",
            )
        )
    else:
        steps_total = len(cycle.step_statuses)
        steps_done = sum(1 for status in cycle.step_statuses if status is StepStatus.DONE)
        cycle_complete = steps_total > 0 and steps_done == steps_total

        if not cycle_complete:
            open_steps = steps_total - steps_done
            reasons.append(
                HealthReason(
                    "CYCLE_INCOMPLETE",
                    Severity.WARNING,
                    f"{open_steps} de {steps_total} etapas da medição em aberto.",
                )
            )

            days_left = (cycle.due_date - today).days
            if days_left < 0:
                reasons.append(
                    HealthReason(
                        "DUE_DATE_PASSED",
                        Severity.BLOCKING,
                        "Prazo de pagamento vencido com etapas em aberto.",
                    )
                )
            elif days_left <= DUE_SOON_DAYS:
                reasons.append(
                    HealthReason(
                        "DUE_SOON",
                        Severity.WARNING,
                        f"Prazo de pagamento vence em {_count_label(days_left, 'dia', 'dias')}.",
                    )
                )

        if cycle.nf_protocol_pending:
            reasons.append(
                HealthReason(
                    "NF_PROTOCOL_PENDING",
                    Severity.BLOCKING,
                    "Protocolo de nota fiscal com pendência.",
                )
            )

        if not cycle.performance_form_done:
            reasons.append(
                HealthReason(
                    "PERFORMANCE_FORM_PENDING",
                    Severity.WARNING,
                    "Formulário de desempenho do período não preenchido.",
                )
            )

        if cycle.sms_required and cycle.sms_compliance_ok is not True:
            reasons.append(
                HealthReason(
                    "SMS_PENDING",
                    Severity.WARNING,
                    "Requisito de SMS pendente.",
                )
            )

    if team is not None and team.allocated_headcount < team.expected_headcount:
        reasons.append(
            HealthReason(
                "HEADCOUNT_BELOW_PLANNED",
                Severity.WARNING,
                "Efetivo abaixo do previsto "
                f"({team.allocated_headcount}/{team.expected_headcount}).",
            )
        )

    if team is not None and team.employees_with_pending_documents > 0:
        employees_label = _count_label(
            team.employees_with_pending_documents, "colaborador", "colaboradores"
        )
        reasons.append(
            HealthReason(
                "EMPLOYEE_DOCUMENTS_PENDING",
                Severity.WARNING,
                f"{employees_label} com documentação incompleta.",
            )
        )

    reasons.sort(key=lambda reason: 0 if reason.severity is Severity.BLOCKING else 1)

    if any(reason.severity is Severity.BLOCKING for reason in reasons):
        return HealthLevel.RED, reasons
    if reasons:
        return HealthLevel.YELLOW, reasons
    return HealthLevel.GREEN, reasons


def ordered_step_statuses(statuses: dict[str, str]) -> tuple[StepStatus, ...]:
    return tuple(
        StepStatus(statuses.get(key.value, StepStatus.PENDING.value)) for key in STEP_ORDER
    )
