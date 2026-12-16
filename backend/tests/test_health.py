from datetime import date, timedelta

from app.domain.cycle_steps import STEP_ORDER, StepStatus
from app.domain.health import (
    CycleSnapshot,
    HealthLevel,
    Severity,
    TeamSnapshot,
    evaluate_contract_health,
    ordered_step_statuses,
)

TODAY = date(2026, 12, 14)

HEALTHY_TEAM = TeamSnapshot(
    expected_headcount=10,
    allocated_headcount=10,
    employees_with_pending_documents=0,
)


def make_cycle(
    *,
    done: int = len(STEP_ORDER),
    due_in_days: int = 20,
    nf_protocol_pending: bool = False,
    performance_form_done: bool = True,
    sms_required: bool = False,
    sms_compliance_ok: bool | None = None,
) -> CycleSnapshot:
    statuses = (StepStatus.DONE,) * done + (StepStatus.PENDING,) * (len(STEP_ORDER) - done)
    return CycleSnapshot(
        due_date=TODAY + timedelta(days=due_in_days),
        step_statuses=statuses,
        nf_protocol_pending=nf_protocol_pending,
        performance_form_done=performance_form_done,
        sms_required=sms_required,
        sms_compliance_ok=sms_compliance_ok,
    )


def codes(reasons) -> list[str]:
    return [reason.code for reason in reasons]


def test_complete_cycle_with_regular_team_is_green():
    level, reasons = evaluate_contract_health(make_cycle(), HEALTHY_TEAM, TODAY)

    assert level is HealthLevel.GREEN
    assert reasons == []


def test_open_steps_turn_contract_yellow():
    level, reasons = evaluate_contract_health(make_cycle(done=3), HEALTHY_TEAM, TODAY)

    assert level is HealthLevel.YELLOW
    assert "CYCLE_INCOMPLETE" in codes(reasons)


def test_missing_cycle_turns_contract_yellow():
    level, reasons = evaluate_contract_health(None, HEALTHY_TEAM, TODAY)

    assert level is HealthLevel.YELLOW
    assert codes(reasons) == ["CYCLE_MISSING"]


def test_nf_protocol_pending_blocks_payment_and_turns_red():
    level, reasons = evaluate_contract_health(
        make_cycle(nf_protocol_pending=True), HEALTHY_TEAM, TODAY
    )

    assert level is HealthLevel.RED
    assert codes(reasons) == ["NF_PROTOCOL_PENDING"]
    assert reasons[0].severity is Severity.BLOCKING


def test_overdue_cycle_with_open_steps_turns_red():
    level, reasons = evaluate_contract_health(
        make_cycle(done=2, due_in_days=-2), HEALTHY_TEAM, TODAY
    )

    assert level is HealthLevel.RED
    assert "DUE_DATE_PASSED" in codes(reasons)


def test_due_date_in_the_past_does_not_block_a_finished_cycle():
    level, reasons = evaluate_contract_health(make_cycle(due_in_days=-2), HEALTHY_TEAM, TODAY)

    assert level is HealthLevel.GREEN
    assert reasons == []


def test_due_date_near_turns_contract_yellow():
    level, reasons = evaluate_contract_health(
        make_cycle(done=3, due_in_days=3), HEALTHY_TEAM, TODAY
    )

    assert level is HealthLevel.YELLOW
    assert "DUE_SOON" in codes(reasons)


def test_performance_form_pending_turns_contract_yellow():
    level, reasons = evaluate_contract_health(
        make_cycle(performance_form_done=False), HEALTHY_TEAM, TODAY
    )

    assert level is HealthLevel.YELLOW
    assert codes(reasons) == ["PERFORMANCE_FORM_PENDING"]


def test_sms_requirement_pending_turns_contract_yellow():
    level, reasons = evaluate_contract_health(
        make_cycle(sms_required=True, sms_compliance_ok=None), HEALTHY_TEAM, TODAY
    )

    assert level is HealthLevel.YELLOW
    assert "SMS_PENDING" in codes(reasons)


def test_sms_requirement_regular_does_not_add_reasons():
    level, reasons = evaluate_contract_health(
        make_cycle(sms_required=True, sms_compliance_ok=True), HEALTHY_TEAM, TODAY
    )

    assert level is HealthLevel.GREEN
    assert reasons == []


def test_team_below_planned_headcount_turns_contract_yellow():
    team = TeamSnapshot(
        expected_headcount=10, allocated_headcount=8, employees_with_pending_documents=0
    )

    level, reasons = evaluate_contract_health(make_cycle(), team, TODAY)

    assert level is HealthLevel.YELLOW
    assert codes(reasons) == ["HEADCOUNT_BELOW_PLANNED"]


def test_pending_employee_documents_turn_contract_yellow():
    team = TeamSnapshot(
        expected_headcount=2, allocated_headcount=2, employees_with_pending_documents=1
    )

    level, reasons = evaluate_contract_health(make_cycle(), team, TODAY)

    assert level is HealthLevel.YELLOW
    assert codes(reasons) == ["EMPLOYEE_DOCUMENTS_PENDING"]


def test_blocking_reasons_are_listed_first():
    team = TeamSnapshot(
        expected_headcount=10, allocated_headcount=8, employees_with_pending_documents=2
    )

    level, reasons = evaluate_contract_health(make_cycle(nf_protocol_pending=True), team, TODAY)

    assert level is HealthLevel.RED
    assert reasons[0].severity is Severity.BLOCKING
    assert reasons[-1].severity is Severity.WARNING


def test_reason_messages_agree_with_the_count():
    single_team = TeamSnapshot(
        expected_headcount=1, allocated_headcount=1, employees_with_pending_documents=1
    )
    plural_team = TeamSnapshot(
        expected_headcount=1, allocated_headcount=1, employees_with_pending_documents=3
    )

    _, single_reasons = evaluate_contract_health(
        make_cycle(done=3, due_in_days=1), single_team, TODAY
    )
    _, plural_reasons = evaluate_contract_health(
        make_cycle(done=3, due_in_days=2), plural_team, TODAY
    )

    messages = {reason.code: reason.message for reason in single_reasons}
    assert messages["DUE_SOON"] == "Prazo de pagamento vence em 1 dia."
    assert messages["EMPLOYEE_DOCUMENTS_PENDING"] == "1 colaborador com documentação incompleta."

    plural_messages = {reason.code: reason.message for reason in plural_reasons}
    assert plural_messages["DUE_SOON"] == "Prazo de pagamento vence em 2 dias."
    assert (
        plural_messages["EMPLOYEE_DOCUMENTS_PENDING"]
        == "3 colaboradores com documentação incompleta."
    )


def test_ordered_step_statuses_follows_the_catalog_order():
    statuses = ordered_step_statuses(
        {
            "POST_MEASUREMENT": "DONE",
            "RO": "IN_PROGRESS",
        }
    )

    assert statuses[0] is StepStatus.IN_PROGRESS
    assert statuses[-1] is StepStatus.DONE
    assert statuses[1] is StepStatus.PENDING
    assert len(statuses) == len(STEP_ORDER)
