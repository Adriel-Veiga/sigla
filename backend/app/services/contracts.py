from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.domain.competence import current_competence
from app.domain.cycle_steps import STEP_ORDER, StepStatus
from app.domain.health import (
    CycleSnapshot,
    HealthLevel,
    HealthReason,
    TeamSnapshot,
    evaluate_contract_health,
    ordered_step_statuses,
)
from app.models import Contract, Cycle
from app.schemas import (
    ContractCreate,
    ContractDetailOut,
    ContractHealthOut,
    ContractHistoryItemOut,
    ContractOut,
    ContractUpdate,
    HealthReasonOut,
)
from app.services.cycles import create_cycle, to_cycle_out
from app.services.employees import to_employee_out
from app.services.errors import DuplicateSapNumberError


def create_contract(
    session: Session,
    payload: ContractCreate,
    today: date | None = None,
    fiscal_id: int | None = None,
) -> Contract:
    contract = Contract(**payload.model_dump(), fiscal_id=fiscal_id)
    session.add(contract)
    try:
        session.flush()
    except IntegrityError as exc:
        session.rollback()
        raise DuplicateSapNumberError(payload.sap_number) from exc

    create_cycle(session, contract, current_competence(today))
    session.commit()
    session.refresh(contract)
    return contract


def update_contract(
    session: Session,
    contract_id: int,
    payload: ContractUpdate,
    fiscal_id: int | None = None,
) -> Contract | None:
    contract = session.scalar(
        _scoped(select(Contract), fiscal_id).where(Contract.id == contract_id)
    )
    if contract is None:
        return None

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(contract, field, value)

    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise DuplicateSapNumberError(payload.sap_number or "") from exc

    session.refresh(contract)
    return contract


def _contract_query():
    return select(Contract).options(
        selectinload(Contract.cycles).selectinload(Cycle.steps),
        selectinload(Contract.employees),
    )


def _scoped(query, fiscal_id: int | None):
    return query if fiscal_id is None else query.where(Contract.fiscal_id == fiscal_id)


def list_contracts(
    session: Session,
    competence: str,
    today: date | None = None,
    fiscal_id: int | None = None,
) -> list[ContractOut]:
    contracts = session.scalars(
        _scoped(_contract_query(), fiscal_id)
        .where(Contract.is_active.is_(True))
        .order_by(Contract.sap_number)
    ).all()
    return [build_contract_out(contract, competence, today) for contract in contracts]


def get_contract_out(
    session: Session,
    contract_id: int,
    competence: str,
    today: date | None = None,
    fiscal_id: int | None = None,
) -> ContractOut | None:
    contract = session.scalar(
        _scoped(_contract_query(), fiscal_id).where(Contract.id == contract_id)
    )
    if contract is None:
        return None
    return build_contract_out(contract, competence, today)


def get_contract_detail(
    session: Session,
    contract_id: int,
    competence: str,
    today: date | None = None,
    fiscal_id: int | None = None,
) -> ContractDetailOut | None:
    contract = session.scalar(
        _scoped(_contract_query(), fiscal_id).where(Contract.id == contract_id)
    )
    if contract is None:
        return None

    reference_day = today or date.today()
    base = build_contract_out(contract, competence, reference_day)
    cycle = next((item for item in contract.cycles if item.competence == competence), None)

    return ContractDetailOut(
        **base.model_dump(),
        admin_inspector=contract.admin_inspector,
        technical_inspector=contract.technical_inspector,
        contractor_name=contract.contractor_name,
        preposto_name=contract.preposto_name,
        preposto_email=contract.preposto_email,
        preposto_phone=contract.preposto_phone,
        competences=sorted(item.competence for item in contract.cycles),
        cycle=to_cycle_out(cycle) if cycle else None,
        employees=[
            to_employee_out(employee)
            for employee in sorted(contract.employees, key=lambda item: item.name)
        ],
        history=build_history(contract, reference_day),
    )


def build_team_snapshot(contract: Contract) -> TeamSnapshot:
    active_employees = [employee for employee in contract.employees if employee.is_active]
    return TeamSnapshot(
        expected_headcount=contract.expected_headcount,
        allocated_headcount=len(active_employees),
        employees_with_pending_documents=sum(
            1
            for employee in active_employees
            if not (employee.integration_done and employee.aso_done and employee.badge_issued)
        ),
    )


def build_cycle_snapshot(contract: Contract, cycle: Cycle) -> CycleSnapshot:
    return CycleSnapshot(
        due_date=cycle.due_date,
        step_statuses=ordered_step_statuses({step.key: step.status for step in cycle.steps}),
        nf_protocol_pending=cycle.nf_protocol_pending,
        performance_form_done=cycle.performance_form_done,
        sms_required=contract.sms_required,
        sms_compliance_ok=cycle.sms_compliance_ok,
    )


def count_done_steps(snapshot: CycleSnapshot) -> int:
    return sum(1 for status in snapshot.step_statuses if status is StepStatus.DONE)


def to_health_out(level: HealthLevel, reasons: list[HealthReason]) -> ContractHealthOut:
    return ContractHealthOut(
        level=level,
        reasons=[
            HealthReasonOut(code=reason.code, severity=reason.severity, message=reason.message)
            for reason in reasons
        ],
    )


def build_history(contract: Contract, today: date) -> list[ContractHistoryItemOut]:
    items: list[ContractHistoryItemOut] = []

    # O efetivo e a documentação são o retrato de hoje, não de cada competência
    # passada; por isso o histórico avalia apenas o fechamento da esteira.
    for cycle in sorted(contract.cycles, key=lambda item: item.competence, reverse=True):
        snapshot = build_cycle_snapshot(contract, cycle)
        level, reasons = evaluate_contract_health(snapshot, None, today)
        items.append(
            ContractHistoryItemOut(
                competence=cycle.competence,
                due_date=cycle.due_date,
                steps_completed=count_done_steps(snapshot),
                steps_total=len(snapshot.step_statuses),
                nf_protocol_pending=cycle.nf_protocol_pending,
                performance_form_done=cycle.performance_form_done,
                sms_compliance_ok=cycle.sms_compliance_ok,
                health=to_health_out(level, reasons),
            )
        )

    return items


def build_contract_out(
    contract: Contract,
    competence: str,
    today: date | None = None,
) -> ContractOut:
    reference_day = today or date.today()
    cycle = next((item for item in contract.cycles if item.competence == competence), None)
    team = build_team_snapshot(contract)

    if cycle is not None:
        snapshot: CycleSnapshot | None = build_cycle_snapshot(contract, cycle)
        steps_completed = count_done_steps(snapshot)
    else:
        snapshot = None
        steps_completed = 0

    level, reasons = evaluate_contract_health(snapshot, team, reference_day)

    return ContractOut(
        id=contract.id,
        sap_number=contract.sap_number,
        object=contract.object,
        global_value_cents=contract.global_value_cents,
        currency=contract.currency,
        manager_name=contract.manager_name,
        sms_required=contract.sms_required,
        expected_headcount=contract.expected_headcount,
        allocated_headcount=team.allocated_headcount,
        employees_with_pending_documents=team.employees_with_pending_documents,
        is_active=contract.is_active,
        competence=competence,
        steps_completed=steps_completed,
        steps_total=len(STEP_ORDER),
        health=to_health_out(level, reasons),
        created_at=contract.created_at,
    )
